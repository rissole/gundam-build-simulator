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
        for k,(a,_) in parts.items():
            bounds(a,(-.85,0,-.60),(.85,.50,.60),k)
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
        clear({k:m for k,m in parts.items() if k.startswith('Rest%d'%j)},lower,uid)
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


def landing():
    from check import engine, grip, clear
    cart = meshset(read(OUT/'engine_cart.glb'))
    early = {201,202,203,204,205,206,207,208,209,210,215,216,217,218,219,222,223,224,225}
    stock = [(np.array(v),t) for uid,v,t in engine(1,('thrust',))
             if uid.startswith('BP-') and int(uid[3:6]) in early]
    assert max(v[:,1].max() for v,t in stock)<=1.37
    tool = read(OUT/'plate_head.glb')
    for kind,y in [('201',.46),('212',.997)]:
        receiver = tree(*combined(list(cart.values())+(stock if kind=='212' else [])))
        for f in np.linspace(0,1,11):
            grip(tool,f)
            mesh = meshset(tool)
            for d in (np.linspace(0,1,21) if f in (0,1) else [0]):
                clear(mesh,receiver,kind,y+d)
    print('Chuck at cart and beside registered thrust parts through t7')


def hand_rack():
    from seats import hand, bays, pads
    rack = meshset(read(KIT/'engine_hand_rack.glb'))['HandRack']
    bounds(rack[0],(-2.49,0,-.34),(2.49,1.38,.34),'frame')
    frame = tree(*rack)
    stock = {k:(np.array(v),t) for k,v,t in hand(b)}
    for uid,x,y,z,angle in bays():
        v,t = stock[uid]
        bounds(v,(-2.46,.46,-.34),(2.46,1.72,.34),uid)
        load = tree(v,t)
        for s in (-1,1):
            for a,q in pads(uid):
                for src,d in [(load,1),(frame,-1)]:
                    h = src.ray_cast((x+s*a,y-d*.02,z+q),(0,d,0))[0]
                    assert h and abs(h.y-y)<EPS,(uid,a,q,h)
        others = tree(*combined([rack]+[m for k,m in stock.items() if k!=uid]))
        for dy in np.linspace(EPS,.025,8):
            assert not others.overlap(tree(v+[0,dy,0],t)),(uid,dy)
        for d in np.linspace(0,.62,32):
            assert not others.overlap(tree(v+[0,.025,d],t)),(uid,d)
        # A clear ray to actual stock, including lower bays under a loaded tier.
        eye = np.array([x,1.63,1.28])
        for target in v[::7]:
            if abs(target[0]-x)>.20 or abs(target[1]-y-.27)>.15:
                continue
            hit = load.ray_cast(eye,target-eye)
            if hit[0] and others.ray_cast(eye,target-eye,hit[3])[0] is None:
                print(uid,'visible at',np.round(hit[0],3))
                break
        else:
            raise AssertionError(uid)
    print('Eight independent aims, rubber contacts and pulls clear')


if __name__=='__main__':
    sys.path.insert(0,str(HERE))
    landing()
    hand_rack()
    plate_rack()
    pit()
