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


def plate_rack():
    from seats import plates, swing, PLATES
    from check import grip, clear
    from math import radians
    stock = list(plates(b))
    tool = read(OUT/'plate_head.glb')
    grip(tool,1)
    head = combined(meshset(tool).values())
    nodes = read(KIT/'engine_plate_rack.glb')
    for j,(uid,v,t) in enumerate(stock):
        parts = meshset(nodes)
        y = PLATES[j][1]
        load = tree(np.array(v),t)
        radius = .435 if j%2 else .53
        for x in (-radius,radius):
            for z in (-.2,.2):
                h = load.ray_cast((x,y-.01,z),(0,1,0))[0]
                assert h and abs(h.y-y)<EPS,(uid,x,z,h)
                rest = tree(*combined(parts.values()))
                assert abs(rest.ray_cast((x,y+.01,z),(0,-1,0))[0].y-y)<EPS
        steel = tree(*combined(parts.values()))
        offset = .010 if j%2==0 else .043
        for dy in np.linspace(EPS,1,41):
            clear({'plate':(np.array(v),t),'head':(head[0]+[0,y+offset,0],head[1])},steel,uid,dy)
        if j==3:
            break
        lower = tree(*combined((np.array(a),f) for _,a,f in stock[j+1:]))
        moving = {k:o for k,o in nodes.items() if k.startswith('Rest%d'%j)}
        stationary = tree(*combined(m for k,m in parts.items() if k not in moving))
        for f in np.linspace(0,1,31):
            for name,o in moving.items():
                o.rotation_mode = 'XYZ'
                o.rotation_euler.z = radians(f*swing(name))
            mesh = meshset(moving)
            clear(mesh,lower,uid)
            clear(mesh,stationary,uid)
    print('Four plates seated, six jaws clear of rack, vertical picks and three swings')


if __name__=='__main__':
    sys.path.insert(0,str(HERE))
    plate_rack()
    pit()
