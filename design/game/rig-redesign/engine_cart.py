"""BT1. Two receivers for the inverted booster chamber. Metres in P, Q, A.
Run python3 -B design/game/rig-redesign/engine_cart.py from the repository root.
"""
import csv
import json
import struct
import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "design/game/workshop-upper-body"))
import WB3
from WB3 import kit, zones
import thrust as t
from thrust import pol, plus, post, bar, box, Tool, O, UP, mine

CENTRES = (135, 315)
BEARINGS = tuple(b+d for b in CENTRES for d in (-22.5, 22.5))
PARK = .174
SEAT = -1.920
STOP = .030
RELEASE = .024
CART = (*WB3.CART, .450+t.FL1)
PREP = (1.60, 18.50, 1.70-.900)
FLANGE = t.one("BP-201").placed[0]
HEAD = t.one("BP-228").placed
TRANSFER = mine(12, 12)
LOWER = mine(1, 11)+t.PUMP
CLOSED = LOWER+mine(12, 18)


def check(parts, gauges, context, offsets=(O,)):
    for offset in offsets:
        for part in parts:
            for g in gauges:
                overlap = kit.meet(part, g, offset, budget=1200)
                assert not overlap, (context, part.key, offset, overlap, g.lo, g.hi)


def xyz(piece):
    return {v for face, *_ in piece.faces() for v in face}


def chamber(side):
    # whole.in_place: only the two pieces of bench work and their hardware
    # move round nine of the sixteen holes. Never mirror the fuel and gas ports.
    return [q.moved(kit.turned(O, UP, 202.5)) if side < 0 and q.piece.page in ("c1", "c2")
            else q for q in t.CHAMB]


def deck():
    pads = [post(s*.5, q, .190, .29, .055) for s in (-1, 1) for q in (-.27, .17)]
    pins = [post(s*.58, -.06, .170, .29, .0122) for s in (-1, 1)]
    for pad in pads:
        for v in pad.faces[-2]:
            assert FLANGE.depth((*v[:2], .189)) > .0009
    for s in (-1, 1):
        assert FLANGE.depth((s*.58, -.06, .175)) < -.012
        assert FLANGE.depth((s*.58, -.046, .175)) > .001
    check(CLOSED, [Tool([p]) for p in pads+pins], "flange, sockets and pins")
    print("Four flange pads and two expanding pins clear the frame and plugs")


def fork(b, stroke=PARK, drop=0, shaft=True):
    """At working angle. Housing envelopes absorb all telescoping overlap."""
    a = SEAT+drop
    fixed = [bar(pol(b, .625, a+.035), pol(b, .91, a+.035), .048, .046)] if shaft else []
    for angle in (b-22.5, b+22.5):
        fixed.append(bar(pol(b, .640, a+.035), pol(angle, .656, a+.035), .045, .046))
        fixed += t.spin([box(.478+stroke, .726, -.024, .024, a+.012, a+.058)], angle)
    yield Tool(fixed)
    for angle in (b-22.5, b+22.5):
        # The nose wraps an existing screw head. Bore stays open 18 mm deep.
        p = .452+stroke
        nose = [box(p-.028, p+.032, -.024, .024, a, a+.050)]
        cut = [post(p, 0, a-.005, a+.018, .0125, m=24)]
        yield kit.Piece("BP-249", "shoe", "t12", t.spin(nose, angle), "", "", "",
                        cut=t.spin(cut, angle)).placed[0]


def fixtures(station):
    if station == CART:
        posts = [Tool([post(*pol(a, .910)[:2], SEAT+.012, .39, .044)]) for a in CENTRES]
        panel = Tool([box(.25,.525,-.69,-.538, CART[2]-1.37, CART[2]-.18)])
        return posts+[panel]
    # Beam ends bolt into the service bed. Nothing between the worker and the ports.
    return [Tool([box(s*.643-.041, s*.643+.041, -.69, 1.83, SEAT+.010, SEAT+.105)])
            for s in (-1, 1)]


def support():
    flare = next(q for q in t.CHAMB if q.key == "BP-157")
    screws = [q for q in t.CHAMB if q.key == "H-12035@wedge"]
    for b in BEARINGS:
        centre = pol(b, .452, SEAT)
        assert sum(q.depth(plus(centre, (0, 0, .006))) > 0 for q in screws) == 1
        for sign in (-1, 1):
            for r in (.429, .452, .471):
                u = plus(pol(b, r, SEAT-.0005), pol(b+90, sign*.020))
                assert flare.depth(u) > .0004
                assert flare.depth(plus(u, (0, 0, .001))) < 0
    # Shared support rectangle. A gravity seat with four pockets and no upward action.
    u, v, _ = pol(22.5, .452)
    assert u > .417 and v > .172
    for station in (PREP, CART):
        assert math.isclose(station[2]-SEAT, 2.72 if station == PREP else 2.56)
        for b in CENTRES:
            for piece in fork(b):
                assert max(abs(x) for p in xyz(piece) for x in p[:2]) < .700
    print("Four screw pockets and 24 flare contacts. Half spans %.3f / %.3f" % (u, v))


def clearance():
    # Centre shaft along P,Q at bearing b. Roll the whole unloaded fork clear of the
    # axle delivery projection. Then retract it along the shaft toward the mast.
    closed_radius = max(math.hypot(x,y) for q in t.CHAMB for x,y,z in xyz(q))
    assert closed_radius < .522   # invariant under the nine-hole rotation
    towers = fixtures(CART)
    check(CLOSED, towers, "fixed columns")
    for b in CENTRES:
        for part in fork(b, PARK, RELEASE, shaft=False):
            # The axial coordinate of every point is invariant when folding.
            projection = min(kit._dot(p, pol(b, 1)) for p in xyz(part))
            assert projection-closed_radius > .022
            pivot = pol(b, .640, SEAT+RELEASE+.035)
            for i in range(19):
                pose = part.moved(kit.turned(pivot, pol(b, 1), 5*i))
                corners = xyz(pose)
                assert all(max(abs(x), abs(y)) < .70 for x,y,z in corners)
            stowed = pose.moved(pol(b, .176))
            pv = [(kit._dot(p, pol(b, 1)), kit._dot(p, pol(b+90, 1))) for p in xyz(stowed)]
            assert min(u for u,v in pv) > .710 and max(u for u,v in pv) < .870 and max(abs(v) for u,v in pv) < .037
        witness = Tool(t.spin([box(.710, .870, -.037, .037, -2.22, .19)], b))
        check(CLOSED, [witness], "stowed vertical projection")
    # The closed chamber enters along A. At the pilot stop the underside of its
    # flare is 30 mm above the soles. The forks slide in, then the crane lowers.
    for side in (1,-1):
        unit = chamber(side)
        held = unit+TRANSFER
        for station in (PREP, CART):
            load = unit if station == PREP else held
            fixed = fixtures(station)
            for b in CENTRES:
                fixed.extend(fork(b))
            check(load, fixed, ("entry", side), [t.down(STOP+i*.02) for i in range(87)])
        for b in CENTRES:
            for i in range(30):
                arm = list(fork(b, PARK*i/29))
                check(held, arm, "slide in", [t.down(STOP)])
                check(held, list(fork(b, PARK*i/29, RELEASE)), "slide out")
            seats = list(fork(b, 0))
            check(held, seats, "land", [t.down(i*.001) for i in range(31)])
            check(held, seats, "unload", [(0,0,-i*.001) for i in range(25)])
            # At 24 mm below landing height all lips clear the screw heads.
            check(held, list(fork(b, 0, RELEASE)), "withdraw")
            check(LOWER+mine(13, 15), seats, "fastened")
    print("Both engines clear the service brackets, cart posts and fork strokes")


def visibility(point, parts, station=CART, crouch=False):
    # Floor poses on a clear 1.17 m approach arc. Ray to the tool grip or the
    # working end of an insertion ghost, never through the load by assumption.
    a = math.degrees(math.atan2(point[1],point[0]))
    for i in range(0, 181, 10):
        for sign in (1,-1):
            angle = a+i*sign
            eye = pol(angle, 1.17, station[2]-(.93 if crouch else 1.63))
            x,y,_ = eye
            if max(abs(x),abs(y)) < .985 or (abs(x) < 1.18 and abs(y) < .42):
                continue
            if station == PREP and x < -.92:
                continue
            if math.dist(point, eye) > 2.35:
                continue
            delta = [p-e for p,e in zip(point, eye)]
            gauge = Tool([t.rod(eye, delta, math.dist(point,eye)-.004, .003)])
            if not any(kit.meet(gauge,q,budget=350) for q in parts):
                return round(angle%360,1)
    raise AssertionError(("no floor ray", point))


def setup():
    # Check the original six separate staged insertions, including earlier
    # fasteners. Find one of the authored ways around each pipe in this order.
    placed = t.CHAMB+fixtures(PREP)+[g for b in CENTRES for g in fork(b,0)]
    ways, eyes = [], []
    for i,q in enumerate(HEAD):
        c = t.FUEL if i < 3 else t.GAS
        p = t.BOLTED[i]
        for j,path in enumerate(t.screwpath(p[:2], c, .055 if i < 3 else .045)):
            if not t.clash([q], placed, path[:-1], "flange screw"):
                break
        else:
            raise AssertionError(("no way in for",i))
        ways.append(j)
        eyes.append(visibility((*p[:2],-.889), placed, PREP, True))
        placed.append(q)
    for pn, way, point in (
            ("BP-241", [(*pol(225,.06)[:2],.35),pol(225,.06)], (.128,.128,-.890)),
            ("BP-229", [(0,0,.35)], (.386,0,-.813))):
        part = t.one(pn).placed
        assert not t.clash(part,placed,way,pn)
        eyes.append(visibility(point, placed, PREP, True))
        placed.extend(part)
    print("t12 paths", ways, "crouch bearings", eyes)
    for pn in t.FIRST:
        assert not t.clash(t.one(pn).placed, LOWER, [t.down(.2)], pn)
    seals = t.one("OR-080").placed+t.one("BP-230").placed
    assert not t.clash(t.CHAMB+TRANSFER, LOWER+seals, [t.down(.60)], "six pilots")
    assert not t.clash(t.one("H-08035").placed, LOWER+t.CHAMB+TRANSFER+seals,
                       [(0,0,.05)], "clip corner")


def driver(p, angle, out=0, rise=0):
    """Offset key fed through the open side. The corner uses a thin socket."""
    x,y,_ = p
    joint = tuple(plus((x,y,-.844+rise), pol(angle,out)))
    end = tuple(plus(joint, pol(angle,.42)))
    h = joint[:2]
    if p == t.CORNER:
        gauges = [post(*h,-.883+rise,-.870+rise,.0083,.0066),
                  post(*h,-.870+rise,joint[2],.003)]
    else:
        gauges = [post(*h,-.890+rise,joint[2],.0025)]
    gauges.append(bar(joint,end,.007,.007))
    return end, Tool(gauges)


def torque():
    # Each 30 degree throw is contiguous, not a count of separate free angles.
    frame = fixtures(CART)+[g for b in CENTRES for g in fork(b,0)]
    inside = frame+LOWER+t.CHAMB+mine(12,13)
    eyes = []
    for p, start in zip(t.FUELPTS+t.GASPTS,(30,60,292,10,185,225,235),strict=True):
        # Both ends of the throw admit the key. Reverse the feed to remove.
        for a in (start,start+30):
            for i in range(61):
                tool = driver(p,a,i*.01,.010)[1]
                check(inside,[tool],("enter",p,a,i))
            for i in range(11):
                check(inside,[driver(p,a,0,i*.001)[1]],("socket",p,a,i))
        for a in range(start,start+31):
            end, key = driver(p,a)
            check(inside,[key],("swing",p,a))
            if a==start+15:
                eyes.append(visibility(end,inside))
    print("t13 seven key throws, floor bearings",eyes)
    # Check both matched halves in order, then each pin and retainer.
    eyes = []
    pairs = list(zip(t.one("W-16").placed, t.one("H-16055").placed, strict=True))
    star = (0,6,3,9,1,7,4,10,2,8,5,11)
    assert sorted(star) == list(range(len(pairs)))
    for q in mine(14,14)+[q for i in star for q in pairs[i]]:
        way = [q.turn(v) for v in q.piece.way[:-1]]
        assert not t.clash([q],inside,way,"closure"), q.key
        inside.append(q)
    for a in (150,330):
        pt = plus(pol(a,.431), pol(a+90,.034))
        check(inside,[Tool([post(*pt[:2],-1.19,-.946,.006)])], ("seam driver",a))
        eyes.append(visibility((*pt[:2],-1.19),inside))
    for i in star:
        a = t.M16[i]
        p = pol(a,.39)
        check(inside,[Tool([post(*p[:2],-1.30,-.9795,.0135)])],("M16",a))
        eyes.append(visibility((*p[:2],-1.30),inside))
    print("t14–15 two halves, two pins, two seam keepers and twelve M16. Floor bearings",eyes)


def bearing_triangles(source, model):
    """Triangles on the exposed bearing face, including the actual M19 cutouts."""
    data, blob = model
    node = next(n for n in data['nodes'] if n['name']==source['node'])
    pts = iter(WB3.vertices(source, model))
    for prim in data['meshes'][node['mesh']]['primitives']:
        pos = data['accessors'][prim['attributes']['POSITION']]
        points = [next(pts) for i in range(pos['count'])]
        ind = data['accessors'][prim['indices']]
        view = data['bufferViews'][ind['bufferView']]
        assert prim.get('mode',4)==4 and 'byteStride' not in view
        offset = view.get('byteOffset',0)+ind.get('byteOffset',0)
        code = {5123:'H',5125:'I'}[ind['componentType']]
        indices = struct.unpack_from('<'+str(ind['count'])+code, blob, offset)
        for i in range(0,len(indices),3):
            tri = [points[k] for k in indices[i:i+3]]
            if all(abs(z-SEAT)<.00001 for x,y,z in tri):
                yield tri


def contains(tri,p):
    sides = [(v[0]-u[0])*(p[1]-u[1])-(v[1]-u[1])*(p[0]-u[0])
             for u,v in zip(tri,tri[1:]+tri[:1])]
    return (min(sides)>=-1e-10 or max(sides)<=1e-10) and abs(sum(sides))>1e-10


def readback():
    register = json.loads((ROOT/'game/workshop/assets/boosters/rest/booster-rest.json').read_text())
    models = {}
    for hand in (1,2):
        sources = [s for s in register['sources'].values() if s['sub']=='chamber' and s['unit']==hand]
        source = next(s for s in sources if s['seat']=='BP-157')
        bolts = [s for s in sources if s['seat']=='H-12035@wedge']
        for item in (source, *bolts):
            k = item['model']
            if k not in models:
                models[k] = WB3.read(ROOT/register['models'][k])
        triangles = list(bearing_triangles(source, models[source['model']]))
        assert len(bolts)==16
        for angle in BEARINGS:
            p = pol(angle,.452,SEAT)
            bolt = next(s for s in bolts if math.dist(s['position'], (p[0],p[2],-p[1])) < .00001)
            for x,y,z in WB3.vertices(bolt, models[bolt['model']]):
                if z > SEAT:
                    assert math.dist((x,y),p[:2]) < .00937 and z <= SEAT+.01201
            for radial in (.429,.440,.452,.462,.471):
                for side in (-.020,-.015,.015,.020):
                    pt = plus(pol(angle,radial),pol(angle+90,side))
                    assert any(contains(tri,pt) for tri in triangles)
    print("GLB: eight screw heads clear the wells, 160 bearing points on BP-157")


def loading():
    # A stock mass at each bbox centre is only an estimate. Reserve another
    # 80 mm of static offset in either principal direction at the four shoes.
    with (WB3.PARTS/'storage.csv').open() as source:
        weights = {row['part_no']: float(row['kg_each']) for row in csv.DictReader(source)}
    for side in (1,-1):
        unit = chamber(side)
        for stage in (unit,unit+TRANSFER,unit+CLOSED):
            assert len(stage) in (159,167,453)
            samples = [(weights[kit.short(q.key)],[(a+b)/2 for a,b in zip(q.lo,q.hi)]) for q in stage]
            kg = sum(m for m,p in samples)
            centre = tuple(sum(m*p[i] for m,p in samples)/kg for i in range(3))
            if len(stage)==453:
                assert kg < 1200 and abs(centre[0])<.5 and -.27<centre[1]<.17
            else:
                u,v,_ = pol(22.5,.452)
                assert kg < 500 and all(abs(kit._dot(centre,pol(a,1)))+.08 < limit
                                        for a,limit in ((135,u),(225,v)))
            print("side %+d, %d pieces, %.1f kg, projected centre %.3f %.3f" %
                  (side,len(stage),kg,*centre[:2]))


def controls():
    # Sight from beside the north-east tower's small control panel to
    # the nearer pressure carriage, then from the south rider to the one
    # visible stop. The far load cells repeat at the appropriate control.
    stand = (.39,-1.16,CART[2]-1.63)
    assert math.hypot(*stand[:2]) > 1.17
    for h in (.57,.78,.98,1.22):
        assert math.dist(stand,(.39,-.69,CART[2]-h)) < 1.30
    for side in (1,-1):
        unit = chamber(side)
        eyes = [(stand, pol(315,.76,SEAT+.010)),
                ((0,2.35,-4.33),pol(112.5,.644,SEAT+.01))]
        for eye,aim in eyes:
            delta = [v-u for u,v in zip(eye,aim)]
            test = Tool([t.rod(eye,delta,math.dist(eye,aim)-.012,.004)])
            check(unit+CLOSED, [test], "near carriage view")
    print("Four panel reaches and two near-carriage views per side")


def travel():
    # WB3 checks both approaches from the benches. Here include the dangling
    # plug below the chamber, service receiver, deck, hoist arm and service bed.
    layout, hip = zones.load()
    hall = layout["workshop"]["parts_hall"]
    # The installed benches have no legacy pod field. Bound the entire
    # span and station swing, including both long assemblies, at once.
    blocks = [(u.id,r) for u in zones.units(layout,hip).values() for r in u.rects]
    blocks.append(("trolley_home",zones.KEEP_CLEAR["trolley_home"]))
    rails = [r for key,r in blocks if key=="arm_cassette"]
    blocks.append(("cassette",tuple(f(c) for f,c in zip((min,max,min,max),zip(*rails)))))
    work = layout["workshop"]
    pallet = work["rail"]["pallet"]
    for key in ("right_foot","pallet_rest"):
        x,_,z = (work["foot_storage"][key] if key=="right_foot" else work[key])["position"]
        blocks.append((key,zones.rect(x,z+pallet["centre"],2*pallet["lugs"]["x"][1],pallet["length"])))
    for bench in hall["benches"]:
        for s in [bench["span"],*bench["stations"]]:
            blocks.append((s["id"],zones.rect(s["x"],s["z"],bench["x1"]-bench["x0"],2*s["radius"])))
    blocks.extend([("toe",(3.16,3.34,2.61,3.90)),("shoe bench",(.06,4.79,1.49,2.61))])
    obstacles = WB3.overhead(layout,hip,hall,blocks)
    assert math.isclose(CART[2]+.9,1.54) and math.isclose(PREP[2]+.9,1.70)
    assert zones.gap(zones.rect(*WB3.CART,1.4,1.4),WB3.SERVICE) >= zones.WALKWAY
    for start in (PREP,CART):
        arc = zones.rect(*start[:2],2.86,2.86)
        assert zones.inside(arc,[zones.INTERIOR])
        assert all(zones.gap(r,arc)>.04 for k,r,lo,hi in obstacles if k!='cart' and lo<1.75)
    # Low service approach is over an empty floor. Its bracket ends are high
    # enough for the 1.70 m player capsule even with the chamber present.
    assert PREP[2]-max(q.hi[2] for q in fixtures(PREP))>2.50
    # The west approach between stations stays past the loaded axle end.
    west = min(q.lo[0] for q in t.CHAMB+TRANSFER if PREP[2]-q.hi[2] <= 1.85)
    passage = PREP[0]+west-(CART[0]+.9)
    assert passage >= max(.9,zones.WALKWAY)
    print("Between loaded axle and chamber to 1.85 m: %.3f m" % passage)
    lowest = .900+max(q.hi[2] for q in TRANSFER)
    assert .087 < lowest < .088
    arms = ('receiver', (PREP[0]-.684,PREP[0]+.684,PREP[1]-.70,20.33),2.50,2.72)
    # Repeat the affected WB3 high legs and approach with the new X.
    for start in WB3.FLARES:
        route = [(start,10.,WB3.ROW_Z),(PREP[0],10.,WB3.ROW_Z),
                 (PREP[0],10.,PREP[1]),(PREP[0],1.70,PREP[1])]
        for a,b in zip(route,route[1:]):
            for half,low,high,dz in ((.58,0,3.50,(0,0)),(.80,1.70,3.95,(2.35,2.35)),
                                      (.25,3.50,4.40,(0,2.35)),
                                      (.72,3.50,work["crane"]["bridge_y"]-.15-max(a[1],b[1]),(0,0))):
                sweep = (min(a[0],b[0])-half,max(a[0],b[0])+half,
                         min(a[2],b[2])+dz[0]-half,max(a[2],b[2])+dz[1]+half)
                assert zones.inside(sweep,[zones.INTERIOR])
                for k,r,base,top in obstacles:
                    assert max(zones.gap(sweep,r),min(a[1],b[1])+low-top,base-max(a[1],b[1])-high)>.04,(k,a,b)
    margin = math.inf
    points = [(PREP[0],1.70), (PREP[0],3.25), (CART[0],3.25), (CART[0],1.54)]
    for i,((x1,y1),(x2,y2)) in enumerate(zip(points,points[1:])):
        for half,low,high,dz,what in ((.58,-lowest,3.50,(0,0),'load'),
                                    (.80,1.70,3.95,(2.35,2.35),'rider'),
                                    (.25,3.50,4.40,(0,2.35),'arm')):
            sweep = (min(x1,x2)-half,max(x1,x2)+half,
                     CART[1]+dz[0]-half,CART[1]+dz[1]+half)
            for k,r,base,top in obstacles+[arms]:
                if what=='load' and ((i==0 and k=='receiver') or (i==2 and k=='cart')):
                    continue  # exact mating geometry above
                margin = min(margin,max(zones.gap(sweep,r),min(y1,y2)+low-top,base-max(y1,y2)-high))
    assert margin>.04, margin
    print("Service crossing and descent, occupied floor margin %.3f m" % margin)


def interlocks():
    # Sensor contracts for the two transfers. An absent contact or incomplete
    # group cannot advance even when every other condition is already true.
    pressure = {f"loaded_{b}" for b in BEARINGS}
    pins = {f"pinned_{b}" for b in BEARINGS}
    deck_locks = {"castors","feet","clamp_l","clamp_r","cart_home"}
    crane = {"magnets","frame_latched","weight_taken"}
    guide = {"chamber_centre","clocked","pilot_stop","travel_braked"}
    landed = {"low_detent","four_wells","zero_speed"} | pressure | pins
    barrel = {"half_a","half_b","pin_a","pin_b","keeper_a","keeper_b"}
    bolts = {f"pair_{i}" for i in range(12)}
    lines = {f"port_{n}" for n in range(7)} | {"actuator"}
    stages = {
        "align service forks": crane | guide | {"service_empty"},
        "land at service": crane | guide | pins | {"service_home"},
        "release at service": landed | {"service_home"},
        "prepare": landed | {"frame_clear","service_home"},
        "lift clear of service wells": crane | {"six_tips","clip","lead","sealed_ports","cart_ready"},
        "retract service": crane | {"lifted_30","shoes_unloaded"},
        "cross": crane | deck_locks | {"service_retracted","height","cart_open","lane_clear"},
        "align cart forks": crane | guide | deck_locks | {"two_seals","six_tips","clip","lead"},
        "lower": crane | deck_locks | pins | guide,
        "release at cart": deck_locks | landed | {"pilots_seated","two_seals"},
        "wind": deck_locks | landed | {"frame_clear"},
        "close halves": deck_locks | landed | lines | {"frame_clear"},
        "fasten": deck_locks | landed | lines | barrel,
        "transfer to barrel": deck_locks | landed | lines | barrel | bolts,
        "back off": deck_locks | lines | barrel | bolts | {"barrel_loaded","shoes_unloaded","stable"},
        "withdraw": deck_locks | bolts | barrel | {"barrel_loaded","down_24","shoes_unloaded"},
        "lift engine": crane | bolts | barrel | {"cart_retracted","t18","clamps_open","lane_clear"},
    }
    refused = 0
    for name,needed in stages.items():
        def allowed(signals):
            return needed <= signals and not signals & {"blocked","moving","stale"}
        assert allowed(needed)
        for signal in needed:
            assert not allowed(needed-{signal}), (name,signal)
            refused += 1
        for bad in ("blocked","moving","stale"):
            assert not allowed(needed|{bad})
            refused += 1
    # Follow the primary support while stopping at every transfer. A seat
    # carries the load during hand work. It can never pass from air to air.
    route = [("hoist","service"), ("service","hoist"), ("hoist","cart"), ("cart","barrel")]
    occupied = frozenset({"hoist"})
    def move(leg,state,action,owner):
        old = state
        if action=="take":
            if len(state)==1 and (next(iter(state)),owner) == route[leg]:
                return state|{owner}
        elif owner==route[leg][0] and state==frozenset(route[leg]):
            return state-{owner}
        return old
    for leg,(old,new) in enumerate(route):
        assert move(leg,occupied,"release",old)==occupied
        both = move(leg,occupied,"take",new)
        assert both=={old,new}
        assert move(leg,both,"release",new)==both
        occupied = move(leg,both,"release",old)
        assert occupied=={new}
    print("Receiver contract:",len(stages),"transitions,",refused,
          "single-fault refusals and four supported handoffs")


if __name__ == "__main__":
    assert not kit.ONLY
    deck()
    support()
    readback()
    loading()
    controls()
    travel()
    interlocks()
    setup()
    torque()
    clearance()
