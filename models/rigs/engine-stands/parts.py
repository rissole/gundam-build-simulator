"""Read the game's registered nodes including each occurrence's rotation."""
import sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.dont_write_bytecode = True
sys.path.insert(0,str(ROOT/'design/game/workshop-upper-body'))
import WB4 as b
OUT = HERE/'output'
XS = (-1.035,-.345,.345,1.035)
BLOCK = (-1.765,0,2.34)


def axle(side, full=True):
    for uid,s in b.REG['sources'].items():
        if s['sub']!='thrust' or s['unit']!=1 or s['family'] not in (
                'BP-203','BP-204','BP-202','BP-205','BP-206','BP-207','H-10040','H-08040'):
            continue
        if not full and s['family']!='BP-203':
            continue
        v,t = b.mesh(uid)
        if v[0][0]*side>0:
            yield uid,[(side*q,1.45-side*p,a) for p,q,a in v],t


def engine(unit=1,sub=None):
    for uid,s in b.REG['sources'].items():
        if s['sub'] in (sub or ('thrust','pump','chamber')) and s['unit']==unit:
            v,t = b.mesh(uid)
            yield uid,[(p,.64-a,q) for p,q,a in v],t


def pose(nodes,hub=0,roll=0,jack=0,shoes=0,latch=0,dock=0):
    """Fractions from exported rests, absolute. Do not accumulate transforms."""
    from math import radians
    for name,o in nodes.items():
        if name.startswith('Hub'):
            o.location.x = .816-.176*hub
        if name.startswith('Stage'):
            o.location.x = .828-.088*hub
        if name.startswith('Roll'):
            o.rotation_mode = 'XYZ'
            o.rotation_euler.x = radians(90*(1-roll))
        if name.startswith('Jack'):
            o.location.z = .024*jack
        if name.startswith('Slide'):
            o.location.x = .597-.087*shoes
        if name.startswith('Ram'):
            o.location.x = -.058-.087*shoes
        if name.startswith('Latch'):
            o.location.y = .011+.013*latch
        if name.startswith('Draw'):
            o.location.z = .423+.027*dock
        if name.startswith('Foot'):
            o.location.z = .038*(1-dock)
        if name.startswith('Brake'):
            o.rotation_euler.x = radians(16*dock)


def controls(nodes,f):
    from math import radians,cos,sin
    for name,o in nodes.items():
        if name.startswith('Collet'):
            a = radians(90*int(name[-1]))
            o.location = (.00030*f*cos(a),.00030*f*sin(a),0)
        if name=='GrabHandle':
            o.location.x = -.093+.088*f
        if name=='TBar':
            o.location.z = .693+.174*f
        if name=='Sector':
            o.rotation_mode = 'XYZ'
            o.rotation_euler.y = radians(-45+90*f)
        if name=='Wheel':
            o.rotation_mode = 'XYZ'
            o.rotation_euler.y = radians(360*f)
        if name.startswith('Rise'):
            o.location.y = .004*f
