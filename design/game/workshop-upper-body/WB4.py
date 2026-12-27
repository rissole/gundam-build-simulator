"""Chamber transfers through c15. Metres, degrees. Read the actual workshop exports."""
import json
import math
import struct
import sys
from functools import cache
from itertools import product

sys.dont_write_bytecode = True
import WB3 as W
from WB3 import chamber as C, kit, ROOT, PIVOT, PAD

ASSETS = ROOT / 'game/workshop/assets'
REG = json.loads((ASSETS/'boosters/rest/booster-rest.json').read_text())
EPS = .000003  # allow micrometres at shared faces in single precision
X, Y, Z = (1, 0, 0), (0, 1, 0), (0, 0, 1)


@cache
def glb(model):
    return W.read(ROOT / REG['models'][model])


@cache
def mesh(uid):
    """Vertices and triangles in engine coordinates P,Q,A."""
    s = REG['sources'][uid]
    d, blob = glb(s['model'])
    node = next(n for n in d['nodes'] if n['name'] == s['node'])
    verts = list(W.vertices(s, (d, blob)))
    return verts, indices_for(d, blob, node, len(verts))


def indices_for(d, blob, node, count):
    offset, tris = 0, []
    for p in d['meshes'][node['mesh']]['primitives']:
        assert p.get('mode', 4) == 4
        a = d['accessors'][p['indices']]
        view = d['bufferViews'][a['bufferView']]
        start = view.get('byteOffset', 0)+a.get('byteOffset', 0)
        fmt = {5123:'H', 5125:'I'}[a['componentType']]
        assert a['count'] % 3 == 0 and 'byteStride' not in view
        indices = struct.unpack_from('<'+str(a['count'])+fmt, blob, start)
        tris.extend(tuple(offset+i for i in indices[j:j+3]) for j in range(0,len(indices),3))
        offset += d['accessors'][p['attributes']['POSITION']]['count']
    assert offset == count
    return tris


def local(p, angle):
    c, s = trig(angle)
    x,y,z = p
    return (x*c+y*s, y*c-x*s, z)


@cache
def trig(angle):
    return math.cos(math.radians(angle)), math.sin(math.radians(angle))


def group(part):
    for uid, s in REG['sources'].items():
        if s['sub'] == 'chamber' and s['unit'] == 1 and s['seat'] == part:
            yield uid


@cache
def faces(part, angle=0, bell=False):
    """Place the gauge's radial jaw at +X. Convert once per jaw plane."""
    out = []
    for uid in group(part):
        verts, tris = mesh(uid)
        v = [local(W.level(p) if bell else p, angle) for p in verts]
        out.extend((v[i],v[j],v[k]) for i,j,k in tris)
    assert out, part
    return out


def cut(poly, values):
    """Clip a convex polygon to the positive side of a plane."""
    if min(values) >= 0:
        return poly
    if max(values) < 0:
        return []
    out = []
    a, u = poly[-1], values[-1]
    for b,v in zip(poly,values):
        if (u >= 0) != (v >= 0):
            t = u/(u-v)
            out.append(tuple(x+t*(y-x) for x,y in zip(a,b)))
        if v >= 0:
            out.append(b)
        a,u = b,v
    return out


def window(poly, spans):
    for i, (lo,hi) in enumerate(spans):
        poly = cut(poly, [p[i]-lo for p in poly])
        if not poly:
            return []
        poly = cut(poly, [hi-p[i] for p in poly])
        if not poly:
            return []
    return poly


def empty(tris, r, t, a):
    """Open box sweep from free space. A touching face is allowed."""
    spans = [(lo+EPS, hi-EPS) for lo,hi in (r,t,a)]
    assert all(lo < hi for lo,hi in spans)
    for tri in tris:
        for i,(lo,hi) in enumerate(spans):
            if all(v[i] < lo for v in tri) or all(v[i] > hi for v in tri):
                break
        else:
            assert not window(tri, spans), (r,t,a,tri)


def bearing(tris, r, t, at):
    """Triangle area actually backing a rectangular foot on a flat land."""
    area = 0.
    for tri in tris:
        if all(abs(v[2]-at) < EPS for v in tri):
            poly = window(tri,(r,t))
            area += abs(sum(a[0]*b[1]-b[0]*a[1] for a,b in zip(poly,poly[1:]+poly[:1])))/2
    fraction = area/((r[1]-r[0])*(t[1]-t[0]))
    assert .9999 < fraction < 1.0001, (r,t,at,fraction)


def boxes(part, n=20):
    """Conservative OBB per angular sector in bell axes. Include all edge cuts."""
    tris = faces(part, bell=True)
    result = []
    half = math.tan(math.pi/n)
    for i in range(n):
        angle = (i+.5)*360/n
        points = []
        for tri in tris:
            f = [local(p, angle) for p in tri]
            f = cut(f,[x*half+y for x,y,z in f])
            if f:
                points.extend(cut(f,[x*half-y for x,y,z in f]))
        spans = tuple((min(v)-.00025,max(v)+.00025) for v in zip(*points))
        if max(math.dist(local(p,-angle),PIVOT) for p in product(*spans)) > .548:
            # The thick side's widest lower corner does not extend up to
            # the highest face. Split just the affected wedges.
            assert part == 'BP-156'
            for sign in (1,-1):
                half_points = []
                for tri in tris:
                    f = cut(tri,[sign*(z-.330) for x,y,z in tri])
                    f = [local(p,angle) for p in f]
                    if f:
                        f = cut(f,[x*half+y for x,y,z in f])
                    if f:
                        half_points.extend(cut(f,[x*half-y for x,y,z in f]))
                assert half_points
                result.append((angle, tuple((min(v)-.00025,max(v)+.00025) for v in zip(*half_points))))
        else:
            result.append((angle,spans))
    return result


def sectors():
    result = []
    for part in ('BP-151','BP-156'):
        cuts = boxes(part)
        assert len(cuts) == (20 if part == 'BP-151' else 26)
        for angle, spans in cuts:
            # Do not expand shared seating faces into their neighbours.
            lo, hi = spans[2]
            spans = (*spans[:2], (max(.06,lo),min(.24,hi)) if part == 'BP-151'
                     else (max(.24,lo),hi))
            result.extend(local(p,-angle) for p in product(*spans))
    # Also include the seven catch and dowel seats, all four track screws
    # and both extremes of the spring-loaded parts.
    for part in ('BP-152','BP-153','BP-154','BP-155','D-10030','H-06016@catch','H-12035@track'):
        for uid in group(part):
            v, _ = mesh(uid)
            spans = [(min(d)-.00025,max(d)+.00025) for d in zip(*map(W.level,v))]
            result.extend(product(*spans))
            if part in ('BP-152','BP-155'):
                result.extend(C.plus(p,C.pol(45,.0135)) for p in product(*spans))
    radius = max(math.dist(p, PIVOT) for p in result)
    print('G/H max corner', round(radius,6),max(result,key=lambda p:math.dist(p,PIVOT)))
    assert radius < .55
    return result


def wedge():
    # The three stock feet meet the underside. Opposite them the gripper
    # reaches through the bore and deploys clear of the destination track.
    for angle in (45,165,285):
        ring = faces('BP-151',angle,True)
        taper = faces('BP-156',angle,True)
        for tris,r,h in ((ring,.477,.06),(taper,.450,.24)):
            bearing(tris,(r-.006,r+.006),(-.006,.006),h)
            empty(tris,(r-.006,r+.006),(-.006,.006),(h-.08,h))
    for angle in (105,225,345):
        taper = faces('BP-156',angle,True)
        ring = faces('BP-151',angle,True)
        t = (-.009,.009)
        # Lower a folded foot. Slide under, rise 4 mm to bear, reverse
        # into the empty bore between dowel seating and the four screws.
        empty(taper,(.304,.350),t,(.224,.525))
        empty(taper,(.304,.452),t,(.224,.24))
        bearing(taper,(.436,.452),t,.24)
        empty(ring,(.304,.452),t,(.224,.6))
    print('Both stock faces, three wedge hooks and ring handoff clear')


def pilots():
    # Two aligning pins on inclined sockets. Guide on the unoccupied
    # M12 threads before lifting. Leave all screw seats free afterwards.
    for a in (90,270):
        taper = faces('BP-156',a)
        empty(taper,(.449,.455),(-.003,.003),(-1.946,-1.80))
        bearing(taper,(.441,.463),(.008,.016),C.TOP)
    print('Wedge pilots and top lands clear')


def pair():
    # Down beside the closed work. Each bracket slides into the space
    # below a track. Only then raise the inner blade and extend its tooth.
    for angle in C.ring_of(4,85):
        tris = faces('BP-151',angle,True)
        width = (-.010,.010)
        empty(tris,(.438,.547),width,(-.136,.06))
        bearing(tris,(.477,.487),width,.06)
        empty(tris,(.438,.459),width,(-.136,.205))
        empty(tris,(.455,.479),width,(.17,.21))
        for plane in (.17,.21):
            bearing(tris,(.469,.479),width,plane)
        # Outer carrier can descend with the brackets folded outside
        # both rings and the entrance pins. It stays retracted at release.
        for part in ('BP-151','BP-156','BP-154','BP-155','D-10030'):
            empty(faces(part,angle,True),(.529,.547),width,(-.136,.7))
        # Stock feet do not occupy the bracket's swept slot.
        for foot in (45,165,285):
            assert math.dist(C.pol(angle,.477),C.pol(foot,.477)) > .036
    print('Four lower heels and four split teeth on both track faces')


def body():
    for a in C.ring_of(6,30):
        for part, r, h, sign in [('BP-157',.425,-1.935,-1),('BP-178',.326,-.9,1)]:
            tris = faces(part,a)
            bearing(tris,(r-.006,r+.006),(-.006,.006),h)
            sweep = sorted((h,h+sign*.15))
            empty(tris,(r-.006,r+.006),(-.006,.006),sweep)
            if sign > 0:
                for k in ('BP-180','BP-185','BP-189'):
                    empty(faces(k,a),(r-.006,r+.006),(-.006,.006),sweep)
    for a in (0,90,180,270):
        rim = faces('BP-161',a)
        for h,sign in [(-1.765,-1),(-1.735,1)]:
            t = (-.010,.010)
            sweep = sorted((h,h+sign*.019))
            empty(rim,(.474,.539),t,sweep)
            bearing(rim,(.476,.494),t,h)
            for part in ('BP-157','BP-160','H-10035@armour'):
                empty(faces(part,a),(.474,.539),t,sweep)
        empty(rim,(.5,.539),t,(-1.784,-1.716))
    # Index against the full 26 mm shanks of two spokes, not the screws.
    # Paired keys slide in below the rim and rise either side of a spoke.
    for a in (11.25,191.25):
        for side in (-1,1):
            t = sorted((side*.0133,side*.022))
            for part in ('BP-157','BP-160','BP-161','H-10035@armour'):
                tris = faces(part,a)
                empty(tris,(.423,.535),t,(-1.8,-1.772))
                empty(tris,(.423,.441),t,(-1.8,-1.744))
        spoke = faces('BP-160',a)
        assert any(.423 <= x <= .441 for tri in spoke for x,y,z in
                   window(tri,((.423,.441),(-.013,.013),(-1.756,-1.744))))
    print('Flare and guide contacts, four rim clamps and two spoke keys')


def tools():
    for sign in (-1,1):
        center = .0235*sign
        for part in ('BP-151','BP-153','BP-154','BP-155'):
            empty(faces(part,45,True),(.5,.68),(center-.004,center+.004),(.096,.104))
    empty(faces('BP-156',0,True),(.4745,.4805),(-.003,.003),(.223,.254))
    # Hex bit shafts behind the recessed M12 heads and on the open flange.
    for a in C.ring_of(4,22.5):
        empty(faces('BP-156',a,True),(.4735,.4815),(-.004,.004),(.268,.54))
    for a in C.holes16:
        for part in ('BP-156','BP-157'):
            bearing(faces(part,a),(.447,.457),(.008,.014),C.TOP)
        empty(faces('BP-157',a),(.442,.462),(-.01,.01),(-1.908,-1.809))
    print('Two cap, four track and sixteen flange driver paths')


def minus(a,b):
    return tuple(x-y for x,y in zip(a,b))


def sight(tris, eye, target):
    """Open line segment against the actual panel and platform triangles."""
    vec = minus(target,eye)
    for key,tri in tris:
        a,b,c = tri
        e,f = minus(b,a),minus(c,a)
        d = kit._cross(vec,f)
        det = kit._dot(e,d)
        if abs(det)<1e-10:
            continue
        s = minus(eye,a)
        u = kit._dot(s,d)/det
        if 0 <= u <= 1:
            q = kit._cross(s,e)
            v = kit._dot(vec,q)/det
            if 0 <= v <= 1-u and EPS < kit._dot(f,q)/det < 1-EPS:
                return key
    return None


def platform():
    d,b = W.read(ASSETS/'crane-hook-platform.glb')
    tris = []
    positions = {}
    def visit(node,origin,rot):
        assert 'scale' not in node and 'matrix' not in node
        at = C.plus(origin,kit._mv(rot,node.get('translation',(0,0,0))))
        orient = kit._mm(rot,W.core_storage.turned(node.get('rotation',[0,0,0,1])))
        positions[node['name']] = at
        for j in node.get('children',[]):
            visit(d['nodes'][j],at,orient)
        if 'mesh' not in node:
            return
        vertices = []
        for p in d['meshes'][node['mesh']]['primitives']:
            acc = d['accessors'][p['attributes']['POSITION']]
            view = d['bufferViews'][acc['bufferView']]
            start = view.get('byteOffset',0)+acc.get('byteOffset',0)
            for i in range(acc['count']):
                point = struct.unpack_from('<3f',b,start+i*view.get('byteStride',12))
                vertices.append(C.plus(at,kit._mv(orient,point)))
        for i,j,k in indices_for(d,b,node,len(vertices)):
            tris.append((node['name'], (vertices[i],vertices[j],vertices[k])))
    deck = next(n for n in d['nodes'] if n['name']=='Platform')
    for j in deck['children']:
        visit(d['nodes'][j],(0,0,0),(X,Y,Z))
    return tris,positions


def rider():
    tris, caps = platform()
    # Positions in the moving deck's axes. Its +X is south, away from
    # the hook. Inboard rail, control struts and every button are occluders.
    caps["Turn"] = (-.455, .89+.172*.65, .52)
    eye = (-.10,1.63,.15)
    button_size = .34*.65/2
    # New kit cap and its narrow post, in the unused opposite corner.
    bx,_,bz = caps['Turn']
    assert abs(bz)+button_size < .64 and abs(bx)+button_size < .64
    assert math.hypot(bx+button_size-eye[0],bz-button_size-eye[2]) > .26
    distances = []
    for key in ('Operate','Magnets','Turn'):
        assert caps[key][0] < eye[0]
        assert sight(tris,eye,caps[key]) in (None,key)
        distances.append(math.dist(eye,caps[key]))
    for target in ((-2.35,-1.8,0),(-2.35,-1.6,0),(-2.35,-1.44,0),
                   (-2.35,-.765,0),(-1.88,-1.8,0),(-1.88,-1.44,0)):
        assert not sight(tris,eye,target)
        assert max(eye[2],target[2]) < bz-button_size
    assert max(distances) < 2.35
    print('Rider',eye,'switch reach %.3f' % max(distances))


def dot2(a,b):
    return a[0]*b[0]+a[1]*b[1]


def access():
    # Bore at A=-1.920. Target the exposed end of the screw head.
    # Check the complete run to the head against a cylinder containing
    # the other body and the two receiving lips, even on the sloping side.
    layout, hip = W.zones.load()
    blocks = [r for u in W.zones.units(layout,hip).values() for r in u.rects]
    blocks += [(3.16,3.34,2.61,3.90),(.06,4.79,1.49,2.61)]
    for unit, x in enumerate(W.FLARES):
        other = W.FLARES[1-unit]-x
        eyes = []
        for z in (.72,3.16):
            for j in range(-26,27):
                dx = j*.05
                foot = W.zones.rect(x+dx,z,.56,.56)
                if all(W.zones.gap(foot,b)>.01 for b in blocks):
                    eyes.append((dx,z-W.ROW_Z,-.9-(1.63-PAD)))
        shots = []
        for a in C.holes16:
            p = C.pol(a,.452,-1.908)
            good = []
            for e in eyes:
                d = minus(e,p)
                if math.dist(p,e)>2.35 or dot2(p,d)<=0:
                    continue
                def radius(at):
                    return math.hypot(*(v+(at-p[2])*u/d[2] for v,u in zip(p[:2],d[:2])))
                if radius(-1.920)<.480 or radius(-1.935)<.527:
                    continue
                u = (other-p[0],-p[1])
                t = max(0,min(1,dot2(u,d)/dot2(d,d)))
                if math.dist(u,(t*d[0],t*d[1])) < .56:
                    continue
                good.append(e)
            assert good,(unit,a)
            shots.append(len(good))
        print('c15',x,'minimum clear floor samples per head',min(shots))


def turnover():
    # Both pivots lie between the extended side arms. The load turns
    # *between* them. The hanger stays vertical and slews at travel height.
    s = sectors()
    assert all(abs(v)<.53 for u,v,w in s)
    arms = (.551,.564)
    # Four outer brackets, not only the collar, also turn with the load.
    brackets = [local(p,-az) for p in product((.529,.547),(-.010,.010),(.024,.219))
                for az in C.ring_of(4,85)]
    assert max(abs(p[1]) for p in brackets) < arms[0]
    assert max(math.dist(p,PIVOT) for p in brackets) < .60
    # The collar clears the wedge when lowered straight from above.
    taper = [W.level(p) for p in mesh('BP-156__001')[0]]
    assert max(math.dist(p[:2],PIVOT[:2]) for p in taper) < .536
    # The body clamp is an annulus on two offset arms. Include the arm
    # offsets and the four bottom keys in the sphere about the midpoint.
    body_points = []
    for q in C.pieces:
        if q.page not in ('c1','c2','c15'):
            for item in q.placed:
                body_points.extend(p for face,*_ in item.faces() for p in face)
    body_radius = max(math.dist(p,(0,0,-1.4175)) for p in body_points)
    assert body_radius < .71 and max(math.hypot(x,y) for x,y,a in body_points)<.51
    assert math.hypot(.547,1.8-1.4175)<.71
    assert math.hypot(.547,.207-.024)<.58
    # Body flips about P. For the pair the tilt is baked into BELL.
    # A turn about V followed by a high slew puts the indicated face down.
    R,o = kit.BELL[1]
    yaw = math.degrees(math.atan2(R[1][0],R[0][0]))
    tilt = math.degrees(math.asin(R[2][0]))
    frames = REG['frames']
    base, wedge = (W.core_storage.turned(frames[k]['quaternion'])
                   for k in ('booster.left','booster.left.wedge'))
    clock = kit._mm(tuple(zip(*base)),wedge)
    for unit,index in enumerate((0,202.5),1):
        def landed(p):
            x,y,z = local(C.bell_pt(p), -index)
            return (x,-y,-z)
        def gimbal(p):
            x,y,z = p
            c,t = trig(180-tilt)
            return local((c*x+t*z,y,c*z-t*x),-(180-yaw-index))
        for p in (X,Y,Z):
            assert math.dist(minus(landed(p),landed((0,0,0))),gimbal(p))<1e-8
        # Same pair twice, never a reflection. Transfer each existing
        # screw axis into the flare frame and check both fitted views.
        for i,angle in enumerate(C.holes16):
            aligned = local(C.pol(angle,.452),-index)
            dest = C.pol(C.holes16[(i+(unit-1)*9)%16],.452)
            assert math.dist(aligned,dest) < EPS
            if unit == 2:
                x,y,_ = C.pol(angle,.452)
                assert math.dist(kit._mv(clock,(x,0,-y)),(dest[0],0,-dest[1])) < EPS
        # The offset of PIVOT from engine centre travels with the trunnions.
        centre = landed(PIVOT)
        assert math.hypot(*centre[:2])+arms[1] < .58
        # At travel, raise the pair pivot from +.147 to +.270 while
        # still level. Neither mechanism may leave WB3's high-turn box.
        for radius,offset in ((.60,.270),(.71,.5175)):
            assert offset-radius > -.34 and radius < .85 and offset+radius < 3.5
        for p in brackets:
            x,y,h = landed(p)
            assert h > 1.935 and math.hypot(x,y)<.58
        assert all(math.hypot(*landed(p)[:2]) < .58 for p in s)
        assert all(math.hypot(p[0]-PIVOT[0],p[1]) < .58 for p in brackets)
        assert min(landed(p)[2] for p in taper) > 1.935-EPS
        # During withdrawal the collar slides past the lower track. In
        # bell coordinates the collar centre shifts towards negative U.
        # Check every actual vertex near its band, including the parked knob.
        shift = math.tan(math.radians(tilt))
        margin = .536
        for piece in C.pieces:
            if piece.page not in ('c1','c2'):
                continue
            for uid in group(piece.pn):
                for v in mesh(uid)[0]:
                    u,b,w = W.level(v)
                    if w <= .219:
                        for h in (max(.195,w),.219):
                            margin = min(margin,.536-math.hypot(u-PIVOT[0]+(h-w)*shift,b))
        assert margin>.004
        print('Unit',unit,'turn %.3f, slew %.3f, exit gap %.4f' %
              (180-tilt,(180-yaw-index+180)%360-180,margin))
    print('Occupied turnover radius',round(body_radius,5))


def routes():
    layout, hip = W.zones.load()
    hall, _ = W.layout_study(layout,hip)
    blocks, seats = W.fixtures(layout,hip,hall)
    # The heel extends 36 mm below an upright ring, never at the
    # receiving flange. Keep that extra room below all low approaches.
    obstacles = W.overhead(layout,hip,hall,blocks)
    W.flights(layout,seats,[(key,plan,lo,hi+.036) for key,plan,lo,hi in obstacles])
    assert PAD-.036-.350 > .04
    for s in seats:
        assert s['y']-.136-PIVOT[2] > s['pod']['top']+.04
        assert s['radius'] == .55 and s['y']-.55 > s['pod']['top']+.04


def schedule(kind):
    # Proof inputs are physical states. A demand can only move its own
    # mechanism. The receiver holds before the magnets are released.
    ready = {'wedge': ('eight','dowel','knob_home','level','track_shoes'),
             'body': ('c2','c14','spokes','guides','rim_fastened'),
             'pair': ('inverted_body','flange_free','level','four_screws','knob_home')}
    locks = {'wedge': ('three_feet','two_pilots'),
             'body': ('four_rim_jaws','two_keys'),
             'pair': ('four_heels','four_teeth')}
    yield 'dock', ('at_stock','supported','clear',*ready[kind])
    yield 'engage', ('settled','unpowered',*locks[kind])
    yield 'lift', ('magnetic','gripped','source_released','clear')
    if kind != 'wedge':
        yield 'turn', ('high','gripped','magnetic','clear','index_selected')
    yield 'land', ('over_receiver','gripped','magnetic','correct_clock','ready','clear')
    yield 'release', ('on_stops','seat_holds','unloaded','magnetic')
    yield 'withdraw', ('seat_holds','disengaged','jaws_home','clear')
    if kind != 'body':
        yield 'fasten', ('seat_holds','frame_clear','disengaged')


def interlocks():
    """Abstract control contract. Exercise interrupted and out-of-order moves."""
    bad = 0
    for unit in (1,2):
        for kind in ('wedge','body','pair'):
            steps = list(schedule(kind))
            choices = set(dict(steps)) | {'undo','turn'}
            state = dict(unit=unit, task=kind, stage=0, travel=0, stock=True,
                         held=False, landed=False, secure=False)
            def act(cmd,proofs,amount):
                if state['stage'] >= len(steps):
                    return False
                action, required = steps[state['stage']]
                if cmd != action or not set(required) <= proofs:
                    return False
                state['travel'] += amount
                if state['travel'] == 100:
                    state['travel'] = 0
                    state['stage'] += 1
                    if cmd == 'engage':
                        state['held'] = True
                    elif cmd == 'lift':
                        state['stock'] = False
                    elif cmd == 'land':
                        state['landed'] = True
                    elif cmd == 'release':
                        state['held'] = False
                    elif cmd == 'fasten':
                        state['secure'] = True
                assert state['stock'] or state['held'] or state['landed']
                return True
            for action, needs in steps:
                proofs = set(needs)
                for amount in (47,53):
                    saved = dict(state)
                    for missing in proofs:
                        assert not act(action,proofs-{missing},amount) and state == saved
                        bad += 1
                    for other in choices-{action}:
                        assert not act(other,proofs,amount) and state == saved
                        bad += 1
                    state = json.loads(json.dumps(saved))
                    assert act(action,proofs,amount)
            assert state['landed'] and not state['held'] and not state['stock']
            assert state['secure'] == (kind != 'body')
    print('Both engines, six transfers, refused requests',bad)


if __name__ == '__main__':
    rider()
    access()
    pilots()
    pair()
    body()
    tools()
    wedge()
    turnover()
    routes()
    interlocks()
