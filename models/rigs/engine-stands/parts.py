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
