"""Left hand, A11 parked posts, live clamp faces and bench loads.
Run with python3 -B models/arms/src/hand_bench.py.
"""
import ast
import math
import itertools
from pathlib import Path
import subprocess
import sys
import types

sys.path.insert(0,str(Path('design/game/rig-redesign').resolve()))
import mast_cart as mast
from mast_cart import kit, X, Y, Z, O
import palm, thumb, finger, wrist


def branch(name):
    path = 'swarm/A11:design/game/rig-redesign/'+name+'.py'
    return subprocess.check_output(['git','show',path],text=True)


def reference(name):
    module = types.ModuleType(name)
    module.__file__ = str(Path("design/game/rig-redesign",name+".py").resolve())
    sys.modules[name] = module
    exec(compile(branch(name),name,'exec'),vars(module))
    return module


frame = reference('hand_cart_frame')
post = reference('finger_post')
lift = reference('lifting_head')
# Only the clamp definitions. Importing the whole cart requires the other rigs.
source = ast.parse(branch('hand_cart'))
source.body = [f for f in source.body if (
    isinstance(f,ast.FunctionDef) and f.name in ('edge_shoe','jaws','holds','balanced','balance','solve',
        'stands','drive_holds','joint','ringed','bears') or
    isinstance(f,ast.Assign) and getattr(f.targets[0],'id','') in ('PAD','RUB','CHEEK','UP','DROP','EVEN','GRIP','LIGHT','DRIVE','EDGE'))]
exec(compile(source,'hand_cart','exec'))


def check():
    errors = []
    def free(moving, fixed, way=()):
        for q in moving:
            for p in fixed:
                for d in [*kit._steps(way),O]:
                    if kit.meet(q,p,d,budget=450):
                        errors.append((q.key,p.key,d))
                        break

    installed = [q for p in palm.SUB.pieces for q in p.placed]
    free(installed,[q for p in wrist.SUB.pieces if p.pn=='AR-480' for q in p.placed])
    parked = frame.front_post(frame.ASIDE)+post.post(frame.PARKED)+post.parked()
    for p in palm.SUB.pieces:
        if p.page in ('cases','guard','posts','back'):
            free(mast.lower(p.placed),parked,[kit._mv(mast.LEVEL[0],v) for v in p.way])
    height = mast.LEVEL[1][2]+mast.B
    hangs = (mast.LEVEL[1][1]+thumb.T0,height+.48,3.954,height+thumb.Y0-.132)
    covers = mast.lower([q for p in thumb.SUB.pieces if p.page=='covers' for q in p.placed])
    for step in range(13):
        free(covers,lift.moving(hangs,opening=step/12))
        free(covers,lift.moving(hangs,dz=.45*step/12,opening=1))
    def local(p):
        x,t,y = p
        return x,y,-t
    for pn in ('AR-638','AR-639'):
        item = next(q for q in installed if q.key==pn)
        stock = [q for q in installed if q.piece.page in ('cases','guard','posts','back')
                 and (pn=='AR-638' or q.piece.page in ('cases','guard'))]
        for pads,boxes,_,exit_path in holds(pn,0):
            for point,d,*_ in pads:
                u,v = local(point),local(d)
                if item.depth(tuple(x+.001*a for x,a in zip(u,v))) <= 0:
                    errors.append((pn,'missing contact',u))
            for a,b in boxes:
                bounds = sum((sorted(pair) for pair in zip(local(a),local(b))),[])
                free([kit._Wall(kit.box(*bounds),'jaw '+pn)],stock,[O,*map(local,exit_path)])
    print('Boot, thumb lift, parked posts and clamp paths',errors[:8] or 'PASS')
    return errors


def volumes():
    """Signed tetrahedra from indexed GLB triangles, one rigid copy per stock number."""
    import json
    import struct
    result = {}
    for path in Path('models/arms/output').glob('arms_*.glb'):
        if not path.stem.startswith(('arms_finger','arms_hand','arms_palm','arms_thumb')):
            continue
        data = path.read_bytes()
        end = 20+struct.unpack_from('<I',data,12)[0]
        doc = json.loads(data[20:end])
        def read(i):
            a = doc['accessors'][i]
            view = doc['bufferViews'][a['bufferView']]
            offset = end+8+view.get('byteOffset',0)+a.get('byteOffset',0)
            fmt = '<'+{5123:'H',5125:'I',5126:'3f'}[a['componentType']]
            stride = view.get('byteStride',struct.calcsize(fmt))
            return [struct.unpack_from(fmt,data,offset+k*stride) for k in range(a['count'])]
        for node in doc['nodes']:
            if 'mesh' not in node:
                continue
            key = node['extras']['part_id']
            if key in result:
                continue
            volume = 0
            for p in doc['meshes'][node['mesh']]['primitives']:
                points = read(p['attributes']['POSITION'])
                indices = iter(points[i] for i, in read(p['indices']))
                for (a,b,c),(x,y,z),(u,w,t) in zip(indices,indices,indices):
                    volume += a*(y*t-z*w)+b*(z*u-x*t)+c*(x*w-y*u)
            result[key] = abs(volume)/6
    return result


def clamp_loads(weight):
    """A11 loads on the guard and plate during handling and tightening."""
    def point(p):
        return p[0],p[1]+mast.LEVEL[1][1],p[2]+mast.B+mast.LEVEL[1][2]
    stock = mast.lower([q for p in palm.SUB.pieces for q in p.placed])
    for pn in ('AR-638','AR-639'):
        q = next(q for q in stock if q.key==pn)
        kg = weight(q.piece)
        middle = kit.centre(q,1500)
        pads = [(point(p[0]),p[1],p[2] if len(p)>2 else 0.) for shoe in holds(pn,0) for p in shoe[0]]
        for a,d,_ in pads:
            peg = pn=='AR-638' and not d[0] and a[0]==.5725 and abs(a[2]-point(O)[2])<.6
            assert bears([q],a,d,.0005 if peg else .006+EDGE), (pn,a)
        screws = []
        for part in palm.SUB.pieces:
            if part.page==q.piece.page and hasattr(part,'drive'):
                heads,d,r,length = part.drive
                for head in heads:
                    screws.append((mast.add(mast.UP,mast.put(mast.LEVEL,head)),
                                   kit._mv(mast.LEVEL[0],d),r,length))
        host = [o for o in stock if o is not q and not hasattr(o.piece,'drive')]
        push = stands(q,kg,middle,pads)
        torque = drive_holds(q,kg,middle,pads,host,screws)
        print(pn,'corner push and driver peak pad loads in N',push,torque)
        assert push and torque, pn


def loads():
    from functools import cache
    measured = volumes()
    @cache
    def weight(piece):
        number = kit.short(piece.pn)
        if number in measured:
            density = next((d for k,d in kit.DENSITY if k in piece.made),7800)
            return measured[number]*density
        return kit.weight(piece,3000)
    def mass(parts):
        return frame.total([(weight(q.piece),kit.centre(q,300)) for q in mast.lower(parts)])
    def parts(sub,move=None):
        return [q if move is None else q.moved(move(q.key)) for p in sub.pieces for q in p.placed]
    base = parts(palm.SUB)
    fingers = [finger.sub(abs(y)>.3,y) for y in finger.ROW]
    hand,carry = [],[]
    for closed in (False,True):
        pose = thumb.pose(thumb.FIST if closed else O)
        all_parts = base+parts(thumb.SUB,lambda key:pose[thumb.segment(key)])
        for s in fingers:
            pose = finger.pose(s.at_,finger.FIST if closed else O)
            all_parts += parts(s,lambda key:pose[finger.segment(key)])
        hand.append(mass(all_parts))
    for s in fingers:
        pose = finger.pose(s.at_,(90,0,0))
        kg,(x,f,h) = mass(parts(s,lambda key:pose[finger.segment(key)]))
        carry += [(kg,(x,f+d,h)) for d in (0,post.HANG)]
    kg,(x,f,h) = mass(parts(thumb.SUB))
    moves = [(frame.THUMB_FRONT+d,kg,(x,f+d,h+rise)) for d,rise in
             ((0,0),(0,.35),(frame.THUMB_REAR-frame.THUMB_FRONT,.35))]
    print('Whole hand kg and mast centres',hand)
    print('Digit kg',carry[0][0],carry[2][0],kg)
    frame.prove(carry,moves,hand)
    # Repeat wram.check_grip with the mass moment of each pose.
    import wram
    jaws = [q for p in wram.P if p.pn.startswith('AR-527') for q in p.placed]
    arms = [q.off[2]-.895 for p in wram.P if p.pn=='H-08050@jaw' for q in p.placed]
    def solid(radius,z):
        return any(q.depth((radius*math.cos(1),radius*math.sin(1),z))>0 for q in jaws)
    step = .00001
    deep = max(k for k in range(1,2000) if solid(.056,wram.LOW+k*step))*step
    edge = next(r*step for r in range(4500,6000) if solid(r*step,wram.LOW+deep-step))
    reach = math.sqrt(.05**2-edge**2)
    # A circular jaw must pass AR-476 at every roll. Even with zero
    # play its usable contact depth is bounded by the neck at full tilt.
    swing = max(math.acos(kit._dot(kit._unit(wram.sub(a,b)),v))
                for flex in range(-45,46,9) for side in range(-45,46,9)
                for a,b,u,v in wrist.axes(0,flex,side))
    neck = .010
    limit = .050*math.sin(math.acos((neck+.0005)/.050)-swing)
    pivot = mast.put(mast.LEVEL,wrist.B)[1]
    bad = []
    for label,(kg,(_,f,_)) in zip(('straight','fist'),hand):
        pull = kg*(f-pivot)*9.81/360
        press = pull*1000/(math.pi*(reach*1000)**2)
        apart = pull/(math.pi*reach/edge)
        each = apart*(wram.LOW+reach-.895)*max(arms)/sum(v*v for v in arms)
        if press > 100 or each > .75*36.6*.970:
            # The straight hand is unloaded by rule (wram.md).
            # Retain its counterfactual load for the engineering record.
            if label == 'fist':
                bad.append(label)
            need = math.sqrt(pull*1000/(math.pi*100))/1000
            rim = math.sqrt(.050**2-need**2)
            gap = rim*math.cos(swing)-need*math.sin(swing)-neck
            print(f'At {math.degrees(swing):.3f} degrees even a zero-play lip needs '
                  f'{need*1000:.3f} mm reach vs {limit*1000:.3f} available. '
                  f'Neck gap {gap*1000:.3f}/0.500 mm. '
                  f'Maximum pull {math.pi*(1000*limit)**2*.1:.2f} kN.')
        status = 'UNLOADED (hypothetical)' if label == 'straight' else ('FAIL' if label in bad else 'PASS')
        print(f'Wrist {label} {status} arm {f-pivot:.3f} m, '
              f'{pull:.2f} kN, {press:.1f} MPa on lip and {each:.1f} kN per front screw')
    clamp_loads(weight)
    return bad


if __name__ == '__main__':
    errors = check()
    errors.extend(loads())
    sys.exit(bool(errors))
