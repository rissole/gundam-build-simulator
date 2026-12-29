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


def axle(side, full=True,unit=1):
    for uid,s in b.REG['sources'].items():
        if s['sub']!='thrust' or s['unit']!=unit or s['family'] not in (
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
            o.location.x = .844-.096*hub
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
            o.location.y = -.028+.013*latch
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
            a = radians(11.25+90*int(name[-1]))
            r = (.0125*cos(radians(11.25))-.012)*f
            o.location = (r*cos(a),r*sin(a),0)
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


def grip(nodes,f,turn=0):
    from math import radians
    for name,o in nodes.items():
        if name.startswith('Grip'):
            o.location.x = .275-.1295*f
        elif name.startswith('Quill'):
            o.location.x = .300-.065*f
        elif name.startswith('Trunnion'):
            from mathutils import Matrix
            o.matrix_basis = Matrix.Rotation(radians(turn),4,'X')@Matrix.Rotation(radians(int(name[-1])*180+180),4,'Z')
        elif name.startswith('Chuck'):
            o.location.x = -.012*(1-f)
        elif name.startswith(('Upper','Lower')):
            o.rotation_mode = 'XYZ'
            o.rotation_euler.y = -radians((-110 if name.startswith('Upper') else 120)*(1-f))


def load_parts(kind,side=1):
    if kind=='axle':
        for uid,v,t in axle(side):
            yield uid,[(x,y-.738,z) for x,y,z in v],t
    elif kind=='transfer':
        for uid,v,t in engine(1,('chamber',)):
            yield uid,[(x,y-2.26,z) for x,y,z in v],t
    else:
        v,t = b.mesh('BP-'+kind+'__001')
        a0 = .18 if kind=='201' else -.357
        yield kind,[(p,a0-a,q) for p,q,a in v],t
