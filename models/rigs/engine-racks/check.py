"""Check exported equipment against WM5 and registered stock in Blender."""
import sys
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'engine-stands'))
from check import read, meshset, tree, combined, bounds, OUT, EPS, np, b
KIT = HERE.parents[2]/'game/workshop/assets/rig-kit'


def pit():
    cart = meshset(read(OUT/'engine_cart.glb'))
    v,t = combined(cart.values())
    bounds(v,(-.70,0,-.70),(.70,1.37,.70),'cart')
    m = meshset(read(KIT/'engine_cart_pit.glb'))
    well = tree(*m['Well'])
    pv,pt = m['Platen']
    assert abs(pv[:,1].max()+1.50)<EPS
    parked = tree(v-[0,1.5,0],t)
    assert not parked.overlap(well)
    assert not parked.overlap(tree(pv-[0,EPS,0],pt))
    for i,s in enumerate((-1,1)):
        lv,lt = m['Cover%d'%i]
        assert abs(lv[:,1].max())<EPS and min(s*lv[:,2])>0
        for d in np.linspace(0,.72,37):
            lid = tree(lv+[0,0,d*s],lt)
            assert not lid.overlap(well) and not lid.overlap(parked)
        assert min(s*lv[:,2])+.72>.71
    for y in np.linspace(0,1.50,51):
        assert not well.overlap(tree(pv+[0,y,0],pt))
    print('Cart inside through stroke, covers and platen flush, lid and ram samples clear')


if __name__=='__main__':
    pit()
