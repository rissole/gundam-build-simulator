"""The workshop for the chest, the boosters and the leg engine. Run with python3 plan.py. Metres.

Part numbers, counts and stations come from the design's own CSV lists and sizes from the parts' own
solids (lists.py, measure_lists.py), so this fails when they change and nothing here is typed in.
Options: --homes every number's place, --jobs furniture by job.
"""
import json
import math
import runpy
import sys
from pathlib import Path
from html import escape
from collections import Counter, defaultdict
from itertools import combinations
from functools import lru_cache
from math import ceil, hypot

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(HERE))
import homes as jobs
from lists import BOOKS, FURNITURE, HEAVY, LOW, OVER, TINY, hardware, load as read_lists, many, shelf
layout = json.loads((ROOT/'game/workshop/assets/workshop-layout.json').read_text())
W = layout['workshop']
H = W['parts_hall']
# Import data and geometry only. The old command line defaults also write old drawings.
F6 = runpy.run_path(str(HERE.parent/'handoff/swarm/F6-storage.py'))
F3, Z, units = (F6[k] for k in ('f3','zones','UNITS'))
failures = []
def test(label, ok, detail):
    print('PASS' if ok else 'FAIL', label, detail)
    if not ok:
        failures.append(label)


parts, problems = read_lists()
test('lists and sizes agree', not problems, problems or 'measured from the files on disk')
for b in BOOKS:
    t = [(k, p) for k, p in parts.items() if any(u[0] == b for u in p['uses'])]
    print(b, len(t), 'numbers', sum(n for k, p in t for u, n in p['uses'].items() if u[0] == b), 'pieces',
          round(sum(p['kg']*n for k, p in t for u, n in p['uses'].items() if u[0] == b)), 'kg')

# Rectangles are x0,x1,z0,z1. Orthogonal heights start on the floor.
def rect(x,z,w,d):
    return (x-w/2,x+w/2,z-d/2,z+d/2)
def box(r,h,y=0):
    return (*r[:2],y,y+h,*r[2:])
def centre(r):
    return ((r[0]+r[1])/2,(r[2]+r[3])/2)
def bounds(rs):
    return tuple(op(r[i] for r in rs) for i,op in enumerate([min,max,min,max]))

gone = {'chest_store','core_store','backpack_store','pauldron_stores','right_arm_store',
        'thigh_plate_stand'} | {k for k in units if k.startswith('head_')}
# Component count, using F6 closed edges with the workshop walkway threshold.
def census(after,parked=True):
    pieces = []
    for k,u in units.items():
        if after and k in gone: continue
        if k==('leg_rig' if parked else 'leg_rig_parked'): continue
        if after and k=='orientation_wreck':
            # Low common tray with two tabs, avoiding the stair foot and post.
            pieces.extend((k,q) for q in wreck)
        if after and k=='parts_hall':
            pieces.append((k,(-12.1,12.2,-depth,-.6)))
        else:
            pieces.extend((k,q) for q in u.rects)
    if after:
        pieces.extend((k,q) for k,(q,h) in new.items())

    if after:
        pieces.extend(legstock.items())
        pieces.extend([('aisles 8, 9',(16.25,24.35,-depth,-9.05)),('stand E',rect(-.9,2.4,1.9,1.9)),('engine cart',rect(-.65,18.86,1.4,1.4))])
    parent = list(range(len(pieces)))
    def find(i):
        while i!=parent[i]: i=parent[i]
        return i
    for i,j in combinations(range(len(pieces)),2):
        if Z.gap(pieces[i][1],pieces[j][1])<Z.CLOSED:
            parent[find(i)]=find(j)
    roots=set(map(find,range(len(pieces))))
    tight=set()
    for i,j in combinations(range(len(pieces)),2):
        a,b=find(i),find(j)
        if a!=b and Z.gap(pieces[i][1],pieces[j][1])<Z.WALKWAY-1e-6:
            tight.add(tuple(sorted((a,b))))
    return len(roots),len(tight)
def world():
    # F3 world solids, including posts, lifts and decks. Release the upper wings and rope
    # booms. Bound their parked positions at the two sides and the rear walkway edge.
    fixed = [(k,b) for k,b in F3.solids(tuple(gone)+('left_pauldron_store','right_pauldron_store','arm_park_pedestal')) if k not in gone and
             not k.startswith(('wall_z39','wing_left_20.6/','wing_right_20.6/','rope_boom_rear_'))]
    fixed += [('rear wall',(-14,26,0,25,END,END+.3)),
              ('roof',(-14,26,23.,25.,-8,END)),
              ('open leaf L',(4.8,5.3,20.4,22.4,15.8,24.6)),
              ('open leaf R',(20.7,21.2,20.4,22.4,15.8,24.6)),
              ('stowed booms',(10.4,15.6,21.7,21.9,30.22,30.4))]
    
    fixed += [(k,box(q,h)) for k,(q,h) in new.items()]
    fixed += [('hip rig',box(bounds(units['heavy_module_rig'].rects),2.08)),
              ('hip stocks',box(bounds(units['socket_stands'].rects),1.4)),
              ('upper waist',(10.6,15.4,9.5,12.7,24.8,27.4))]
    return fixed
def load(w,h,d,x=0,y=0,z=0):
    return box(rect(x,z,w,d),h,y)
def sweep(path,loads,skip=(),extra=(),line=True):
    # Exact Minkowski sum for axis-aligned legs. Include the hoist line to the bridge.
    best=(float('inf'),'')
    for a,b in zip(path,path[1:]):
        assert sum(abs(i-j)>1e-6 for i,j in zip(a,b))<=1,(a,b)
        for j,q in enumerate(loads+[load(.18,22.6-min(a[1],b[1]),.18)]):
            hull=tuple(v+(min if i%2==0 else max)(a[i//2],b[i//2]) for i,v in enumerate(q))
            if j==len(loads) and not line: continue
            if j==len(loads): hull=(*hull[:3],22.6,*hull[4:])
            for k,o in fixed+list(extra):
                if k in skip or (j==len(loads) and k=='roof'): continue
                best=min(best,(F3.distance(hull,o),k+(' line' if j==len(loads) else '')))
    return best

def report(name,results):
    g,k=min(results)
    test(name,g>=.1-1e-7,f'{len(results)} paths, {g:.3f} m to {k}')
def via(p,x,y,z,end):
    return [p,(p[0],y,p[2]),(p[0],y,z),(x,y,z),(x,end,z)]

# Sweep even the widest piece at each row limit (conservative common pickup zone).
# Draw with a single world scale per view. Names outside the plan are a key.
ink='#15374a'
paper='#f7f6ef'
dim='#567183'
grey='#d3dee1'
aqua='#50b8a3'
mint='#b6e5d7'
gold='#f2bb55'
salmon='#e38365'
violet='#b6aad9'
white='#ffffff'
def start_svg(w,h,title,subtitle):
    global svg
    svg=[f'<svg xmlns="http://www.w3.org/2000/svg" preserveAspectRatio="xMidYMid meet" viewBox="0 0 {w} {h}" width="{w}" height="{h}">',
         '<title>'+escape(title)+'</title>']
    block(0,0,w,h,paper,'none')
    note(32,43,title,27,ink,'start',True)
    note(33,71,subtitle,15,dim)
def finish(name):
    (HERE/(name+'.svg')).write_text('\n'.join(svg+['</svg>','']))
def block(x,y,w,h,color,edge=ink,t=.85):
    svg.append(f'<rect x="{x:.2f}" y="{y:.2f}" width="{w:.2f}" height="{h:.2f}" fill="{color}" stroke="{edge}" stroke-width="{t}"/>')
def note(x,y,s,size=13,color=ink,align='start',bold=False):
    svg.append(f'<text x="{x:.2f}" y="{y:.2f}" text-anchor="{align}" font-family="Arial" font-size="{size}" font-weight="{700 if bold else 400}" fill="{color}">{escape(str(s))}</text>')
def line(x,y,u,v,color=dim,t=1):
    svg.append(f'<line x1="{x:.2f}" y1="{y:.2f}" x2="{u:.2f}" y2="{v:.2f}" stroke="{color}" stroke-width="{t}"/>')
def view(x0,y0,m,xmin,zmin):
    global X,Y,M
    M=m
    X=lambda x:x0+(x-xmin)*m
    Y=lambda z:y0+(z-zmin)*m
def area(q,color,edge=ink,t=.8):
    a,b,c,d=q
    if Y(d)>Y(c):block(X(a),Y(c),(b-a)*M,Y(d)-Y(c),color,edge,t)
def map_label(x,z,s,size=12,col=ink):
    if s in ('A','R','A2','D','H','G','T'):
        block(X(x)-size*.77,Y(z)-size*.61,size*1.54,size*1.22,white,'none')
    note(X(x),Y(z)+size*.33,s,size,col,'middle',True)
def ruler(x,y,m):
    for i in range(5):block(x+i*m,y,m,6,ink if i%2==0 else white)
    note(x+m*5+10,y+8,'5 m',13)
def map_key(x,y,code,title,sub,color):
    block(x,y-16,36,25,color,'none')
    note(x+18,y+2,code,13,ink,'middle',True)
    note(x+47,y+1,title,15,ink,'start',True)
    note(x+47,y+21,sub,13,dim)

qty, size, mass, owner = Counter(), {}, {}, {}
source = defaultdict(dict)
uses = defaultdict(dict)
kind = {}
drums = {'CH-'+str(i) for i in (191,192,193,194,544)}
qty = {k: p['count'] for k, p in parts.items()}
size = {k: tuple(ceil(v) for v in p['stored']) for k, p in parts.items()}
mass = {k: p['kg'] for k, p in parts.items()}
owner = {k: p['book'] for k, p in parts.items()}
sub = {k: max(p['uses'], key=lambda u: (p['uses'][u], u))[1] for k, p in parts.items()}

# ---- the bank at aisle 3's mouth: what two sections share, while its drawers last
bank = H['fasteners']
clear = {k: tuple(round(1000*v) for v in H['fasteners']['clear'][k]) for k in ('small', 'medium', 'large')}
empty = Counter(d['size'] for d in bank['drawers'] if d['family'] is None)
stocked = {d['family'] for d in bank['drawers'] if d['family']}
both = {k for k, p in parts.items() if hardware(k) and (k in stocked or len({b for b, _ in p['uses']}) > 1)}
drawers = {k: 'stays' for k in both & stocked}
for k in sorted(both-stocked, key=lambda k: (-len(parts[k]['at']), k)):
    s = next((s for s, r in clear.items() if empty[s] and many(size[k], (r[0]+8, r[1], r[2]+8)) >= qty[k]), None)
    if s:
        empty[s] -= 1
        drawers[k] = s
print('bank', len(drawers), 'numbers,', sum(empty.values()), 'drawers still free;', len(both)-len(drawers), 'shared numbers too many for it')

# ---- jobs to faces. A face is an aisle's side: number, then E, W or B for its end wall.
SIDE, EAST = 25, (14.225, 18.275, 22.325)
cx = {s['n']: s['cx'] for s in H['sections']} | {7+i: x for i, x in enumerate(EAST)}
depth = 21.65
start = lambda face: 9.05 if int(face[0]) > 6 else 1.05              # the new rooms begin behind the old wall
pitches = lambda face: 3 if face[1] == 'B' else round((21.05-start(face))/.8)
taken = {}
def reserve(face, j, n, name):
    assert j+n <= pitches(face), (face, j, n, name)
    for i in range(j, j+n):
        assert (face, i) not in taken, (face, i, name, taken.get((face, i)))
        taken[face, i] = name
at = lambda face, z: round((z-start(face))/.8)
order = {}
for c in H['columns']:
    f = str({s['id']: s['n'] for s in H['sections']}[c['section']])+c['face'][0].upper()
    if c['face'] == 'back' and f[0] in '64' or not any(c['families']) and c['section'] != 'legs':
        continue
    if f[1] == 'B':
        continue
    a, b = -c['z1'], -c['z0']
    for j in range(math.floor((a-1.05)/.8+1e-6), ceil((b-1.05)/.8-1e-6)):
        taken[f, j] = 'core' if c['section'].startswith('core') or any(str(v).startswith('PC-') for v in c['families'] if v) else 'proto' if any(str(v)[:2] in ('CH', 'BP', 'SH', 'PD', 'HD') for v in c['families'] if v) else 'lower'
# The end walls of 4 and 6 open: their bins turn onto the east side, by the generator's own rule.
reserve('4E', at('4E', 8.25), 2, 'lower')
reserve('6E', at('6E', 8.25), 3, 'proto')
for j in range(at('5E', 13.85), 25):                                 # the legs' room no part is named for yet
    taken.pop(('5E', j), None)
for j in range(at('5W', 14.65), 25):                                  # the legs' room no part is named for yet
    taken.pop(('5W', j), None)
FACES = {                                                            # job: the runs it fills, in order
    'chest screws': [('6W', 8.25)], 'chest frame': [('6W', 10.65), ('6B', 0), ('6E', 10.65)],
    'cockpit': [('4W', 8.25), ('4E', 9.85)], 'chest armour': [('6E', 10.65), ('3E', 9.85), ('4E', 9.85), ('3W', 15.45), ('4B', 0), ('3B', 0), ('5E', 13.85)],
    'booster screws': [('8E', 9.05)], 'booster frame': [('2E', 10.65), ('2W', 16.25)],
    'booster engines': [('8E', 9.05), ('8B', 0), ('8W', 9.05)], 'booster tops': [('8W', 9.05), ('9W', 9.05), ('9B', 0), ('9E', 9.05)],
    'leg engines': [('1W', 14.65), ('1E', 9.85), ('1B', 0)],
    'engine blankets': [('5W', 14.65), ('5E', 13.85), ('5B', 0)]}     # 1W 14.65 is where its first, bigger parts were to go
section = lambda j: 'pack' if j.startswith('booster') else 'chest' if 'engine' not in j else 'engine'
on_shelves, floor_only = defaultdict(list), []
for k, p in sorted(parts.items()):
    if k not in drawers:
        (on_shelves[jobs.job(k, p)] if shelf(p) else floor_only).append(k)
solved, place_of, bays, need = {}, {}, [], Counter()
for name in FACES:
    have, where = jobs.solve(parts, on_shelves[name])
    solved[name] = have
    # Small drawers nearest the mouth, then shelves, then slots, then the long arms at the far end.
    units_ = [k for k in FURNITURE for _ in range(have[k])]
    if name == 'leg engines':
        units_.sort(key=lambda k: -FURNITURE[k][0])
    if name == 'chest armour':                                       # its long racks need three columns in one run, so they choose first
        units_.sort(key=lambda k: k not in ('r', 'R'))
    most = Counter()
    for kind, i, n in where.values():
        most[kind] = max(most[kind], n)
    if name not in ('leg engines', 'chest armour'):                  # a number with several places needs them together: its kind goes in first
        units_.sort(key=lambda k: most[k] < 3)
    if have['t'] % 2:
        units_.insert(units_.index('t'), 't')                        # half a column kept free beside the odd one
    spots, stay = defaultdict(list), {}
    for at_, kind in enumerate(units_):
        width = FURNITURE[kind][0]
        if kind == 't' and spots.get('half'):
            f, j, half = *spots.pop('half')[0], 1
        else:
            while True:                                              # the next gap wide enough on one face
                free_ = [(f, j) for f, z in FACES[name] for j in range(0 if f[1] == 'B' else at(f, z), pitches(f)-ceil(width)+1)
                         if all((f, j+i) not in taken for i in range(ceil(width)))]
                assert free_, (name, kind, 'no room')
                left_ = sum(u == kind for u in units_[at_:])*width     # a kind that has to stay together goes where all of it fits
                roomy = [p for p in free_ if most[kind] > 2 and sum(q[0] == p[0] for q in free_) >= left_]
                roomy = [p for p in free_ if p[0] == stay.get(kind)] or roomy
                f, j = (roomy or free_)[0]
                if most[kind] > 2:
                    stay[kind] = f
                break
            reserve(f, j, ceil(width), name)
            half = 0
            if kind == 't':
                spots['half'] = [(f, j)]
        need[section(name)] += width if kind != 't' else .5
        bays.append((name, f, j+half*.5, kind))
        for i, r in enumerate(FURNITURE[kind][1]):
            spots[kind, i] += [(f, j+half*.5, n) for n in range(r[0])]
    spots.pop('half', None)
    # Neighbours in the lists stay neighbours on the shelf: page order within a sub-assembly.
    first = {}
    for n, k in enumerate(parts):
        first[k] = n
    # Heavy ones into the low places first, then those with several places, then the rest from the top down.
    is_low = lambda kind, i, p: p[2] < LOW[kind][i]
    for k in sorted(where, key=lambda k: (parts[k]['kg'] <= HEAVY, -where[k][2], first[k])):
        kind, i, n = where[k]
        s = spots[kind, i]
        if parts[k]['kg'] > HEAVY:
            pick = [p for p in s if is_low(kind, i, p)]
        else:
            pick = [p for p in s if not is_low(kind, i, p)] or s
            pick = pick if len(pick) >= n else s
        faces = defaultdict(list)
        for p in pick:
            faces[p[0]].append(p)
        whole_ = min((v for v in faces.values() if len(v) >= n), key=len, default=pick)      # all on one side, the fullest that still has room
        place_of[k] = (kind, i, whole_[:n])
        for p in whole_[:n]:
            s.remove(p)
    if '--jobs' in sys.argv:
        print(name, len(where), 'numbers', sum(FURNITURE[k][0]*n for k, n in have.items()), 'columns', dict(have))
# Screw drawers read from the top left like a catalogue: kind, diameter, length.
def catalogue(k):
    kind, n = k.split('-')
    return 'H L C N W D P R OR'.split().index(kind), *((int(n[:2]), int(n[2:])) if len(n) == 5 else (int(n), 0))
for f, j in [b[1:3] for b in bays if b[0] == 'chest screws' and b[3] == 'h']:
    r = 0
    for k in sorted((k for k, (kind, i, ps) in place_of.items() if kind == 'h' and ps[0][:2] == (f, j)), key=catalogue):
        n = len(place_of[k][2])
        assert r//5 == (r+n-1)//5, (k, 'its drawers are not side by side')
        place_of[k] = 'h', 0, [(f, j, 5*(11-q//5)+q%5) for q in range(r, r+n)]
        r += n
# A left part and its right one stand side by side: the right one changes places with a neighbour of the left.
other = lambda k: k[:-1]+{'L': 'R', 'R': 'L'}.get(k[-1], '') if k[-2:] in ('-L', '-R') else ''
beside = lambda p, q: p[0] == q[0] and abs(p[1]-q[1]) <= 1
apart = [k for k in place_of if k.endswith('-R') and other(k) in place_of and not beside(place_of[k][2][0], place_of[other(k)][2][0])]
for k in apart[:]:
    kind, i, ps = place_of[k]
    swap = next((n for n, (kd, j, q) in place_of.items() if (kd, j, len(q)) == (kind, i, len(ps)) and other(n) not in place_of
                 and (parts[n]['kg'] > HEAVY) == (parts[k]['kg'] > HEAVY) and beside(q[0], place_of[other(k)][2][0])), None)
    if swap:
        place_of[k], place_of[swap] = place_of[swap], place_of[k]
        apart.remove(k)
test('left and right side by side in aisle 6; still apart elsewhere:', not any(place_of[k][2][0][0][0] == '6' for k in apart), apart)
test('every number has one home', set(place_of) | set(drawers) | set(floor_only) == set(parts) and
     len(place_of)+len(drawers)+len(floor_only) == len(parts), f'{len(place_of)} on new shelves, {len(drawers)} in the bank, {len(floor_only)} on the floor')
seen = Counter((f, j, kind, i, n) for kind, i, ps in place_of.values() for f, j, n in ps)
test('one number to a place, and it fits', max(seen.values()) == 1 and all(
     many(size[k], FURNITURE[kind][1][i][1:])*len(ps) >= qty[k] for k, (kind, i, ps) in place_of.items()), len(seen))
heavy_high = [k for k, (kind, i, ps) in place_of.items() if parts[k]['kg'] > HEAVY and any(p[2] >= LOW[kind][i] for p in ps)]
test('everything over 25 kg low, everything under 150 mm in a drawer', not heavy_high and all(
     place_of[k][0] in 'hmc' for k in place_of if max(size[k]) <= TINY), heavy_high[:6] or 'all')
apart = [k for k, (_, _, ps) in place_of.items() if len({p[0] for p in ps}) > 1]
test('bars on the long arms no deeper than the arms',all(size[k][2]<=546 for k in place_of if place_of[k][0] in 'rR'),'546 mm')
test('all of a number on one side of one aisle', not apart, apart or 'every one')
free = Counter()
for n in cx:
    for f in 'EWB':
        if n != 7:
            free[n] += sum((str(n)+f, j) not in taken for j in range(pitches(str(n)+f)))
proto = Counter(f[0] for (f, j), v in taken.items() if v == 'proto')
print('free columns by aisle', dict(free), 'and where the ready-made head, shoulders, chest and backpack parts stand today', dict(proto))
# Arms and head, by what the chest and boosters turned out to need.
own = {b: sum(1 for k, p in parts.items() if p['book'] == b) for b in ('chest', 'pack')}
per = sum(own.values())/sum(need[b] for b in ('chest', 'pack'))
later = {'arms': (800, 'both arms and shoulders: the boosters, also a mirrored pair, plus a fifth for the hands'),
         'head': (290, 'the head: as many as the cockpit')}
est = {k: ceil(n/per) for k, (n, _) in later.items()}
DEEPER = 7                                                           # steps of 0.8 m the arms' three aisles go on by, in their own slice
room = dict(head=free[2]+free[3]+free[4]+free[6]+proto['6']+proto['5'], arms=free[8]+free[9]+33+6*DEEPER)
test('arms and head still fit', all(room[k] >= est[k] for k in est), f'{per:.1f} numbers a column; need {est}, room {room}, aisle 7 opened and aisles 7 to 9 run on to {-depth-.8*DEEPER:.2f} for the arms')
print('at 30% more they need', {k: ceil(1.3*v) for k, v in est.items()}, '; each 0.8 m deeper gives aisles 7 to 9 six columns')
wide_ = Counter()
for name in FACES:
    for k, n in solved[name].items():
        wide_[k] += n
print('furniture', dict(wide_))

def sled(a,b,c):
    if c<80<=b:
        return c+140,a+60,b+ceil(80*c/b)+60
    return c+60,a+60,b+60

def split(space,used):
    x,y,w,h=used
    left=[]
    for a,b,r,t in space:
        if x>=r or y>=t or x+w<=a or y+h<=b:
            left.append((a,b,r,t))
            continue
        if a<x:left.append((a,b,x,t))
        if b<y:left.append((a,b,r,y))
        if r>x+w:left.append((x+w,b,r,t))
        if t>y+h:left.append((a,y+h,r,t))
    return [p for p in left if not any(a<=p[0] and b<=p[1] and r>=p[2] and t>=p[3]
             and (a,b,r,t)!=p for a,b,r,t in left)]

def pack(items,widths,height=2040,mode=0,post=20):
    free=[[(post,0,width-post,height)] for width in widths]
    placed=[]
    score=[lambda w,h:w*h,lambda w,h:max(w,h),lambda w,h:min(w,h)][mode%3]
    for k,count,shapes in sorted(items,key=lambda row:-score(*row[2][0][:2])):
        best=None
        for i,spaces in enumerate(free):
            for x,y,r,t in spaces:
                for w,h,d in shapes:
                    if w+x>r or h+y>t:continue
                    u,v=r-x-w,t-y-h
                    rank=(min(u,v),max(u,v)) if mode<3 else (t-y)*(r-x)-w*h,min(u,v)
                    candidate=rank,i,y,x,w,h,d
                    if best is None or candidate<best:best=candidate
        if best is None:return None
        _,i,y,x,w,h,d=best
        placed.append((k,count,i,x,y,w,h,d))
        free[i]=split(free[i],(x,y,w,h))
    return placed

hook = {k for k in floor_only if parts[k]['carry'] == 'crane'}
files = set(floor_only)-hook
homes = defaultdict(list)
def place(k,n,name,x,y,w,h,d,z=0):
    homes[k].append((name,n,x,y,z,w,h,d))
bounds_mm = {}
END=38.85
future_site=(-11.,24.,END,61.6)
lift=rect(-7.4,10.4,3.3,2.6)
track=rect(-7.4,7.3,1.2,3.6)
work=(-11.6,-3.2,5.3,13.)
new={'lift':(lift,1.),'sockets':(rect(-.975,5.65,2.20,2.8),2.4),       # the width it needs while it turns
     # Q, on the leg members' ground once their frame has sunk: the pair at the east end, the timbers at the west end.
     # The player carries them here for the neck and they stay; never in the head stand's room (head-stand-floor.md).
     'trestles':((-7.6,-3.8,18.9,20.6),1.9),
     'armour':((-10.65,-5.35,13.80,15.40),2.9),
     'lead':((-8.65,-3.35,16.4,17.50),2.1),
     'door':(rect(8.38,7.9,.65,3.44),2.05),
     'thigh L':(rect(-10.05,3.15,1.25,2.76),2.96),
     'thigh R':(rect(-8.,3.15,1.25,2.76),2.96),
     'thigh fronts':((20.76,25.08,19.4,20.4),3.),
     'service':((-1.55,4.45,20.00,21.20),2.95),
     'C0':((-11.30,-5.80,24.40,25.70),3.5),
     'rails':((-5.80,-.85,24.40,25.70),.6),
     'C1':((-11.3,4.2,26.65,27.95),3.50),
     'BP picks':((-11.48,4.02,28.85,30.60),2.40),
     'B0':((-11.3,4.2,31.45,33.35),3.20),
     'B1':((-11.3,4.2,34.25,36.15),3.20),
     'beams':((-11.3,4.2,37.05,38.05),3.22),
     'P0':((5.15,23.95,33.65,35.40),4.20),
     'P1':((5.15,23.95,36.30,38.05),4.20)}
wreck=[(-13.77,-11.05,16.78,17.98),(-11.63,-11.43,16.4,18.91),(-13.38,-13.3,18.3,18.82)]
features={k:u.rects for k,u in units.items() if k not in gone and k!='core_rack'}  # 'door' above
features.update({k:[q] for k,(q,h) in new.items()})
features['parts_hall']=[(-12.1,12.2,-depth,-.6),(16.25,24.35,-depth,-9.05)]
def clearance(q,r):
    return max(r[0]-q[1],q[0]-r[1],r[2]-q[3],q[2]-r[3])
tight=[]
for k,(q,h) in new.items():
    for other,rs in features.items():
        if k==other or (k=='thigh fronts' and other=='crane_columns'):continue
        gap=min(Z.gap(q,r) for r in rs)
        if gap<.75-1e-6 and {k,other}!={'rails','C0'}:tight.append((k,other,round(gap,3)))
    for other,r in {**Z.KEEP_CLEAR,**Z.AISLES}.items():
        if clearance(q,r)<-1e-6 and (k,other)!=('lift','chest_lift'):tight.append((k,other))
    for other,(r,limit) in Z.CORRIDORS.items():
        if clearance(q,r)<0 and h>limit:tight.append((k,other,h))
test('passages, spawn and corridor',not tight,tight[:10] or '0.75 passages, 3.0 ceiling')
test('lift bay',all(Z.gap(work,r)>0 for k,rs in features.items() if k!='lift' for r in rs),work)
legstock={}
for k,t in layout['crane']['tasks'].items():
    if not t['source_support'].startswith('leg_'):continue
    x,_,z=t['source_pose']['position']
    width,length={'shin':(1.4,4.7),'fork':(1.18,2.),'spar':(.92,3.)}[k.replace('right_','')]
    legstock[k]=rect(x,z-.4+length/2,width,length)
test('leg ground places',len(legstock)==6 and all(clearance(q,r)>=.10-1e-6
     for q in legstock.values() for r in [*wreck,*(v[0] for k,v in new.items() if k!='trestles')]),len(legstock))   # they come after it
for parked in [True,False]:
    a,b,*_=census(True,parked)
    test('groups and gaps '+('parked' if parked else 'working'),a<=85 and b<=25,(a,b))
fixed=world()
# Floor stock stands on pull-down carriages with individual stops. There
# is only one row in depth. The broad face is turned toward the picker.
for bed in ('C0','C1','P0','P1','beams','BP picks','rails'):
    (a,b,c,e),h=new[bed]
    bounds_mm[bed]=round((b-a)*1000),round(h*1000)-100,round((e-c)*1000)
for bed in ('C1','P0','P1'):
    keys=[k for k in sorted(files) if owner[k][0].upper()==bed[0] and (bed=='C1' or
          ((owner[k]=='pack' and sub[k] in ('shells','nose','topframe','fins') or owner[k]=='chest' and sub[k]=='front'))==(bed in ('C0','P1')))]
    width,height,_=bounds_mm[bed]
    result=pack([(k,1,[sled(*size[k])]) for k in keys for i in range(qty[k])],[width],height)
    for k,q,i,x,y,w,h,d in result:place(k,q,bed,x,y,w,h,d)
    print(bed,len(keys),'numbers',len(result),'pieces')
crane_stock=[]
bed_of={k:'beams' if owner[k]=='chest' else 'rails' if size[k][0]>4000 else 'BP picks' for k in hook}
def cell(k,bed):
    a,b,c=size[k]
    w,h,d=sled(a,b,c)
    return max(w,c+(140 if bed=='beams' else 80)),h,d
used=lambda bed:20+sum(cell(k,bed)[0]*qty[k] for k in hook if bed_of[k]==bed)
# East of this the crane's way up from the bed meets the left walkway's posts.
REACH={'BP picks':14850,'beams':13200}
for bed in REACH:
    for k in sorted((k for k in hook if bed_of[k]==bed and cell(k,'C0')[2]<=1300),key=lambda k:(-cell(k,bed)[0]*qty[k],k)):
        w=cell(k,'C0')[0]*qty[k]
        if used(bed)-REACH[bed]>0 and used('C0')+w<=bounds_mm['C0'][0]:bed_of[k]='C0'
print('on C0, for the crane:',sorted(k for k in hook if bed_of[k]=='C0'))
for bed in ('beams','BP picks','C0','rails'):
    along=20
    for k in sorted(hook,key=lambda k:(owner[k],k)):
        if bed_of[k]!=bed:continue
        a,b,c=size[k]
        for j in range(qty[k]):
            if bed=='rails':
                place(k,1,bed,75,0,a+60,b+60,c+140,along)          # long channels on edge, across the bed
                along+=c+140
            else:
                w,h,d=cell(k,bed)
                place(k,1,bed,along,0,w,h,d)
                along+=w
            crane_stock.append((k,homes[k][-1]))
    print(bed,'used',along,'of',REACH.get(bed,bounds_mm[bed][2 if bed=='rails' else 0]),'mm')
def overlap(p,q):
    return all(a+d>b and b+e>a for a,b,d,e in zip(p[2:5],q[2:5],p[5:],q[5:]))
bad=[]
cells=defaultdict(list)
for k,ps in homes.items():
    for p in ps:
        limits=bounds_mm[p[0]]
        if min(p[2:5])<0 or any(t>cap for t,cap in zip((p[2]+p[5],p[3]+p[6],p[4]+p[7]),limits)):bad.append((k,'bounds'))
        if any(overlap(p,q) for q in cells[p[0]]):bad.append((k,'overlap'))
        cells[p[0]].append(p)
test('floor stock: every copy, no overlap, 30 mm each side',not bad and set(homes)==set(floor_only) and all(
    sum(p[1] for p in ps)==qty[k] for k,ps in homes.items()),bad[:4] or (len(homes),sum(qty[k] for k in homes)))

# Audit existing jobs before removing sources. Test straight (including
# diagonal) runs against expanded boxes by intersecting parameter intervals.
tasks=layout['crane']['tasks']
rides=layout['crane']['ride']['routes']
def transform(p,angles):
    x,y,z=p
    for axis,t in enumerate(angles):
        c=round(math.cos(math.radians(t)),10)
        s=round(math.sin(math.radians(t)),10)
        if axis==0:y,z=c*y-s*z,s*y+c*z
        if axis==1:x,z=c*x+s*z,c*z-s*x
        if axis==2:x,y=c*x-s*y,s*x+c*y
    return x,y,z
def plus(a,b):return tuple(x+y for x,y in zip(a,b))
def hits(a,b,q,r,pad=.10):
    lo,hi=0.,1.
    for i in range(3):
        left=r[2*i]-q[2*i+1]-pad+1e-7
        right=r[2*i+1]-q[2*i]+pad-1e-7
        if abs(a[i]-b[i])<1e-8:
            if not left<=a[i]<=right:return False
        else:
            u,v=[(x-a[i])/(b[i]-a[i]) for x in (left,right)]
            lo=max(lo,min(u,v))
            hi=min(hi,max(u,v))
    return lo<=hi
retired={'core','core_store','chest','chest_store','backpack','backpack_store',
         'left_pauldron','right_pauldron','right_arm_store'}|{k for k in tasks if k.startswith('head_')}
thigh={'inner_cheek','outer_cheek','rear_inner_plate','rear_outer_plate'}
def old_checks():
    issues=set()
    replaced=set()
    count=legs=contacts=0
    for k,t in tasks.items():
        start=t['source_pose']
        route=t['route_positions']
        assert route[0]==start['position']
        bearing=[transform(p,start['rotation_degrees']) for p in t.get('rack_contacts',[])]
        contacts+=len(bearing)
        legs+=len(route)-1
        source=k.replace('right_','')
        # Bound long stock from the root out beyond the last contact.
        q={'shin':load(1.40,1.55,4.70,y=-.8,z=1.95),
           'fork':load(1.18,1.4,2.,y=-.7,z=.72),
           'spar':load(.92,1.30,3.00,y=-.65,z=1.2)}.get(source,load(.60,.60,.60,y=-.30))
        if source in ('shin','fork','spar'):count+=1
        for dx,dz,own in ([(-.77,0,'thigh L'),(1.28,0,'thigh R')] if k in thigh else [(0,0,'')]):
            path=[plus(p,(dx,0,dz)) if i<=1 else p for i,p in enumerate(route)]
            ride=rides.get(k)
            shapes=[q]+[load(.12,.12,.12,x,y-.06,z) for x,y,z in bearing]
            if ride:
                x,_,z=[m*ride['offset'] for m in ride['side']]
                if k in thigh:x,z=0,-2.5
                shapes.append(load(1.2,2.05,1.2,x,ride['deck_y'],z))
            for key,(r,h) in new.items():
                if key==own:continue
                solid=box(r,h)
                conflict=any(hits(a,b,shape,solid) for shape in shapes for a,b in zip(path,path[1:]))
                for v in bearing:
                    x,y,z=plus(v,path[0])
                    conflict|=hits((x,0,z),(x,y,z),load(.18,.1,.18),solid)
                if conflict:
                    (replaced if k in retired else issues).add((k,key))
    if '--runs' in sys.argv:print('retire before installing',sorted(replaced))
    test('task picks / contacts / segments / leg members',count==6 and not issues and
         not any(obj=='door' and k not in ('core_store','core') for k,obj in replaced),
         (len(tasks),contacts,legs,count,sorted(issues),len(replaced)))
old_checks()

# Clamp the ride at the boarding sill until the suspension is taut. Split
# every vertical segment at that height for an exact piecewise box sweep.
def deck(path,x,z,drop=1.72,w=1.2,d=1.2,skip=(),extra=()):
    p=[(a,max(.10,b-drop),c) for a,b,c in path]
    return sweep(p,[load(w,2.05,d,x,0,z)],skip,extra,False)
seat=W['robot']['chest_seat']
mounted=('back of chest',(10.01,15.99,12.70,17.02,23.70,27.50))
chestpath=[(-7.4,1.2,10.4),(-7.4,13.1,10.4),(13,13.1,10.4),(13,13.1,26),seat]
report('chest',[sweep(chestpath,[load(5.98,4.32,3.8,z=-.4)],('lift','upper waist')),
                deck(chestpath,3.95,0,2.30)])
corepath=[(3.25,1.3,13.255),(3.25,1.44,13.255),(3.25,18,13.255),
          (13,18,13.255),(13,18,28.8),(13,13.35,28.8),(13,13.35,28.455)]
core_ride=deck(corepath,3.95,-2.15,extra=[mounted])
test('core deck clearance',core_ride[0]>=.20,core_ride)
coreload=[load(.94,.94,1.81,y=-.47),load(1.2,.4,1.6,y=.58)]
# The last approach runs up to the dock it then slides into, so the chest's whole box ends before it.
report('core',[sweep(corepath[:-1],coreload,('hip rig',),[mounted]),
               sweep(corepath[-2:],coreload),core_ride])
# The core's slide into the chest and the yoke's way home: core_slice.py.
bellpath=[(3.25,2.3,13),(3.25,17.2,13),(13,17.2,13),(13,17.2,29.25),(13,10.97,29.25)]
framepath=[(3.25,2.3,13),(3.25,17.2,13),(13,17.2,13),(13,17.2,28.5),
           (13,12.1,28.5),(13,12.1,28.46)]
old_bell=deck(bellpath,-3.55,0,extra=[mounted])
print('retired bell deck',round(old_bell[0],3),old_bell[1])
report('bells',[sweep(bellpath,[load(4.41,2.87,1.73)],('gantry_arm_l','gantry_arm_r'),[mounted]),
                deck(bellpath,-3.85,-2.25,extra=[mounted])])
report('frame',[sweep(framepath,[load(5.98,3.04,1.71)],(),[mounted]),
                deck(framepath[:2]+[(3.25,17.2,8.55)],-4.4,4.1,w=2.4,d=4.3),
                deck(framepath[1:],-4.4,-.35,w=2.4,d=4.3,extra=[mounted])])
radius=hypot(4.3,1.8)
yaw=hypot(1.9,1.8)
high=20.40-.08-4.28
for hand,x in [('R',4.55),('L',1.95)]:
    other=[('waiting top',load(1.9,1.8,4.3,1.95,2.3,13))] if hand=='R' else []
    pivot=load(1.9,radius,2*radius,x,2.3,10.85)
    rotate=load(yaw,4.3,yaw,x,2.3,13)
    report('tip '+hand,[min((F3.distance(b,o),k) for b in (pivot,rotate) for k,o in fixed+other)])
    path=[(x,2.3,13),(x,high,13),(8.6,high,13),(8.6,high,29.7 if hand=='R' else 27.8)]
    if hand=='R':path.extend([(14.9,high,29.7),(14.9,high,29.45),(15.4,high,29.45),
                              (15.4,high,28.2),(15.7,high,28.2)])
    else:path.append((10.3,high,27.8))
    u,y,z=path[-1]
    path.extend([(u,y,27.8),(u,y-.41,27.8)])
    report('top '+hand,[sweep(path,[load(2.59,4.24,2.)]),
                        sweep(path[:4],[load(2.59,4.24,2.)],(),[mounted])])
    # Stay on the left as the trolley runs across. The rider's deck
    # remains 3.50 forward after clearing the socket stands.
    rider=[(x,2.3,10.35),(x,high,10.35),(x,high,9.50)]
    rider.extend((8.6,b,c-3.5) for a,b,c in path[2:])
    report('top deck '+hand,[deck(rider,0,0,extra=[mounted])])


# Side lanes for local hoists. Finished groups have separate positions,
# so an empty return never depends on hiding the raw pieces.
shapes=dict(engine=(1.2,2.4,1.2),fan=(1.25,1.25,1.2),fin=(.55,2.3,1.1),
            shell=(.8,2.,1.8),cover=(.65,2.,1.25),nose=(1.7,2.2,1.9),
            bells=(4.41,2.87,1.73))
ready=[]
for bed,items in [('B0',['engine','fan','fin','cover','nose']*2),('B1',['shell']*8+['bells'])]:
    (a,b,c,e),height=new[bed]
    x=a
    for k in items:
        w,h,d=shapes[k]
        assert d<=e-c+1e-6 and h+.15<=height
        ready.append((bed,k,x+.1+w/2,(c+e)/2))
        x+=w+.2
    test('two engine sets '+bed,b-x>=2.7,f'{x-a:.2f} used, {b-x:.2f} m work end')
booster=sum(mass[k]*n for k,p in parts.items() for (b,_),n in p['uses'].items() if b=='pack')
chest_kg=sum(mass[k]*n for k,p in parts.items() for (b,_),n in p['uses'].items() if b=='chest')
frame_kg=sum(mass[k]*n for k,p in parts.items() for (b,x),n in p['uses'].items() if b=='chest' and x=='coreframe')
print(f'chest {chest_kg:.0f} kg, {frame_kg:.0f} of it the core frame ({100*frame_kg/chest_kg:.1f}%); boosters {booster:.0f} kg; heaviest single piece {max(mass.values()):.0f} kg')
def pickup_pos(p):
    face,n,x,y,z,w,h,d=p
    a,b,c,e=new[face][0]
    return (a+(x+w/2)/1000,.10+(y+h/2)/1000,c+(z+d/2)/1000 if face=='rails' else (c+e)/2)
def feed(bed,x,z,base,dims,pack):
    # Bed hoists take the first stroke. The ride joins at 7 m. Use the
    # central west lane to stay out of the tall lift at the aisle corner.
    tx,tz,ty=(3.25,13.,2.30) if pack else (-7.4,10.4,1.2)
    path=[(x,base,z),(x,7,z),(-6.,7,z),(-6.,7,tz),(tx,7,tz),(tx,ty,tz)]
    load_gap=sweep(path,[load(*dims)],(bed,'hip rig' if pack else 'lift'))
    # Carry the deck towards the hall on the stock leg, extend sideways
    # in the west lane, then lower beside the receiving fixture.
    off=3.85 if pack else 2.4
    dz=-2.25 if pack else 0
    board=[(x,7,z-2.4),(-6.,7,z-2.4),(-6.,7,tz-2.4),
           (-6.+off,7,tz-2.4),(-6.+off,7,tz+dz),(tx+off,7,tz+dz),(tx+off,ty,tz+dz)]
    return min(load_gap,deck(board,0,0))
stock_results=defaultdict(list)
for k,p in crane_stock:
    x,y,z=pickup_pos(p)
    w,h,d=[(v-.0)/1000-.06 for v in p[5:]]
    stock_results[p[0]].append(feed(p[0],x,z,.13,(w,h,d),owner[k]=='pack'))
for bed,k,x,z in ready:
    stock_results[bed].append(feed(bed,x,z,.15,shapes[k],True))
for bed,results in sorted(stock_results.items()):report(bed,results)
for k,w,h,d in [('sockets',1.5,2.4,1.6),('armour',3.8,1.50,.3),('trestles',1.,1.9,1.5)]:
    x,z=centre(new[k][0])
    route=via((x,.14,z),-7.4,6.,10.4,1.20)
    report(k,[sweep(route,[load(w,h,d)],(k,'lift')),deck(route[1:],2.8,0)])
# The turntable, the nose stand and the trestles take turns between the hall and the rig: half the way
# from the shelves to the service bed. Only the cart, which needs its hoist, works there.
STAND=(-.9,2.4)
for k,w,h,d in [('nose',1.7,2.2,1.9),('one bell',1.75,2.87,1.75)]:
    x,z=STAND
    report(k+' from its stand to the finished row',[sweep([(x,.15,z),(x,7,z),(-6.,7,z),(-6.,7,32.4),(-6.,.3,32.4)],[load(w,h,d)],('B0','B1','lift'))])
# The chest lift needs the ground the ready-made head and shoulders stood on. Until their own builds
# replace them they stand behind the gantry (in the game since W7), west of the robot's way out and
# between rows C1 and CH. The boosters' rows BP, B0 and B1 want the same ground from slice 5: still open.
EXIT=(8.5,17.5,33.,END)
WAIT={'left pauldron':(-.9,31.45,1.2,1.3),'right pauldron':(-1.3,29.35,1.2,1.3),'head baseplate':(.43,31.37,1.44,1.4),
      'head sides':(-.7,33.66,2.,1.5),'head top':(2.,33.7,1.84,1.6),'head crown':(1.3,35.74,2.6,.24)}
ends={bed:new[bed][0][0]+max(p[2]+p[5] for ps in homes.values() for p in ps if p[0]==bed)/1000 for bed in ('P0','P1')}
spots=[(k,rect(*q)) for k,q in WAIT.items()]
around=[new['C1'][0],new['beams'][0],work,EXIT]
test('ready-made head and shoulders clear of the first rows, the way out and each other',
     all(Z.gap(q,r)>=.75-1e-6 for _,q in spots for r in around) and all(Z.gap(a,b)>=.6 or {j,k}=={'left pauldron','head baseplate'} for (j,a),(k,b) in combinations(spots,2)),
     round(min(Z.gap(a,b) for (_,a),(_,b) in combinations(spots,2)),2))
report('ready-made head and shoulders',[sweep([(x,.3,z),(x,12,z),(-2.5,12,z),(-2.5,12,13.),(3.25,12,13.)],[load(w,2.4,d)],
     ('BP picks','B0','B1','P0','P1','roof')) for x,z,w,d in WAIT.values()])
# The arms' large pieces, by the boosters' metres of floor row and the same fifth more for the hands.
row=lambda bed:max(p[2]+p[5] for ps in homes.values() for p in ps if p[0]==bed)/1000
by_hand=1.2*(row('P0')+row('P1'))
by_crane=1.2*sum((p[7] if p[0]=='rails' else p[5])/1000 for k,p in crane_stock if owner[k]=='pack')
CRANE_EAST=19.                                                        # the crane reaches no further along the rows behind the gantry
east=2*(23.95-CRANE_EAST)
middle=2*CRANE_EAST-ends['P0']-ends['P1']
staging=4.9+5.0                                                       # where the arm cassette and the ready-made right arm stand, clear of the ways to aisles 7 and 9
west=bounds_mm['C0'][0]/1000-row('C0')+max(0,REACH['beams']/1000-row('C1'))         # the free ends of C0 and C1
left=middle-max(0,by_hand-east)+west+staging
test("floor rows for the arms' large pieces",by_hand<=east+middle and left>=by_crane,
     f'by hand {by_hand:.1f} m, by crane {by_crane:.1f} m; free behind the gantry {east+middle:.1f} m, for the crane {left:.1f} m')
print('at 30% more the arms need',round(1.3*(by_hand+by_crane),1),'m of row; there are',round(east+middle+west+staging,1))
# Component-local relief is still a design target, separate from room geometry.
for name,gap,add in [('corner',.08,.04),('waist',.09,.03),('chest',.21,0)]:
    test('local target '+name,gap+add>=.10,f'{gap:.2f} + {add:.2f} m')
# Return walks: a 750 mm strip, straight runs, to the working edge. The trolley is as wide.
def goes_to(book,part,w):
    if book=='engine':return '3'
    if book=='pack':
        return {'bench':'3','rig':'rig','floor':'bell','mobile platform':'bell'}.get(w) or (
            'cart' if 'cart' in w or 'engine' in w else 'trestles' if 'trestle' in w else 'nose' if 'stand' in w else 'robot')
    if part=='dock':return 'dock'
    return {'bench':'S','socket stand':'S','stand':'stand','track':'track','cockpit':'track'}.get(w,'lift')
def path_to(n,d):
    x=cx[n] if n else 4.10
    path=[(x,.25)]
    if n in (8,9):                                                   # out between the foot store and the arm cassette
        path=[(x,-8.60),(x,-8.02),(17.4,-8.02),(17.4,.25)] if n==8 else [(x,-8.60),(x,-8.02),(21.65,-8.02),(21.65,.25)]
        x=path[-1][0]
    if d in ('1','2','3','4'):
        u=21.9 if d in ('1','4') else 19.3
        return path+[(x,.75)]+([(17.4,.75),(17.4,3.05),(u,3.05)] if d in ('1','2') else [(u,.75),(u,.85)])
    if d=='S':return path+[(-2.65,.25),(-2.65,5.65)]
    if d=='trestles':return path+[(-2.65,.25),(-2.65,19.75)]
    if d=='track':
        if n==6:return path+[(-9.025,.25),(-9.025,6.60),(-8.45,6.60)]
        return path+[(-6.025,.25),(-6.025,6.60)]
    if d in ('lift','dock','stand'):
        if n==6:
            path+=[(-11.12,.25)]
            return path+{'lift':[(-11.12,9.40)],'dock':[(-11.12,12.85),(-8.50,12.85)],
                         'stand':[(-11.12,13.38),(-10.25,13.38)]}[d]
        path+=[(-6.025,.25),(-6.025,5.10),(-3.85,5.10)]
        return path+{'lift':[(-3.85,9.40)],'dock':[(-3.85,12.85),(-5.40,12.85)],
                     'stand':[(-3.85,13.38),(-5.55,13.38)]}[d]
    if d=='rig':
        u=2.325 if x<3.25 else 4.45
        return path+[(u,.25),(u,6.1),(3.25,6.1),(3.25,10.5)]
    if d=='cassette':return path+[(12.65,.25),(12.65,-4.)]
    if d in ('nose','bell'):return path+[(STAND[0],.25),(STAND[0],STAND[1]-1.35)]
    path+=[(-2.65,.25),(-2.65,17.44)]
    if d in ('service','trestles','nose','bell','cart'):
        return path+[({'trestles':-1.,'nose':2.9,'bell':.95,'cart':-.65,'service':1.45}[d],17.44)]
    return path+[(-2.65,21.7),(8.2,21.7)]
def walk(n,d):
    path=path_to(n,d)
    obstacles=[(k,r) for k,rs in features.items() if k!='parts_hall' for r in rs]
    if d in ('lift','stand','dock'):obstacles.append(('chest',rect(-7.4,10.4,5.98,3.8)))
    if n in (8,9):obstacles+=[('ready-made right arm',r) for r in units['right_arm_store'].rects]     # it stays until the arms' slice
    length=0.
    for (x,z),(u,v) in zip(path,path[1:]):
        assert x==u or z==v
        rect0=min(x,u),max(x,u),min(z,v),max(z,v)
        near=min((Z.gap(rect0,r),k) for k,r in obstacles)
        if near[0]<.375-1e-6:blocked.add((d,near[1],round(near[0],3)))
        length+=hypot(x-u,z-v)
    return length
blocked=set()
length=lru_cache(None)(walk)
def shelf_z(k):
    kind,i,ps=place_of[k]
    f,j,_=ps[0]
    if f[1]=='B':return int(f[0]),-21.05
    return int(f[0]),-(start(f)+.8*j+.4*FURNITURE[kind][0])
def trip(n,z,d):
    return 2*(length(n,d)+(.975+.25-z if n<7 else .975-8.60-z))
walks=defaultdict(list)
for k,p in parts.items():
    if k in floor_only:continue
    n,z=(0,-1.05) if k in drawers else shelf_z(k)
    for (book,part),where in p['at'].items():
        for w,count in where.items():
            d=goes_to(book,part,w)
            times=1 if p['carry']=='pocket' else ceil(count/2) if p['carry']=='hand' else count
            walks[jobs.job(k,p) if k not in drawers else 'bank',d].append((trip(n,z,d),times))
test('walk strips',not blocked,sorted(blocked) or 'every way is 0.75 m or more')
for (name,d),v in sorted(walks.items()):
    print('walk',name,'to',d,'return: mean',round(sum(a*b for a,b in v)/sum(b for _,b in v),1),'longest',round(max(a for a,_ in v),1),'trips by hand',sum(b for _,b in v))
for b,js in (('chest',('chest screws','chest frame','cockpit','chest armour')),('boosters',('booster screws','booster frame','booster engines','booster tops')),('leg engines',('leg engines',))):
    v=[t for (name,_),w in walks.items() if name in js for t in w]
    print('walk all',b,'mean return',round(sum(a*c for a,c in v)/sum(c for _,c in v),1),'m,',round(sum(a*c for a,c in v)/1000,1),'km if every trip is by hand')

# Draw directly from the addresses and collision boxes. No timestamps,
# system font measurement, random packing order or external resources.
blue='#80b5d5'
olive='#c6cc82'
pink='#f0ada0'
COLOURED={n:section(n) for n in FACES}
palette={'chest':gold,'core':aqua,'pack':violet,'engine':blue,'proto':pink,'lower':grey}
# Measure service positions only after the structural stock has left.
furniture=[rect(-.65,18.86,1.40,1.40)]+[rect(*STAND,w,d) for w,d in ((1.75,1.75),(1.9,1.9),(1.0,1.8))]
test('service stands in turn',all(all(Z.gap(r,q)>=.75-1e-6 for name,rs in features.items()
    if name!='service' for q in rs) for r in furniture),
    'cart, turntable, four-post stand, trestles')
def machine_colour(k):
    if k in ('beams','C0','C1','lead','armour','sockets','lift'):return gold
    if k in ('B0','B1','P0','P1','BP picks','rails','service'):return violet
    if k in ('door','heavy_module_rig'):return aqua
    return grey
def existing(after,crop=False):
    global Y
    if crop:
        raw_y=Y
        Y=lambda z:raw_y(max(-1,z))
    # The outline follows the original stepped walls and the hall extensions.
    area((-13.85,25.85,-8.85,38.85),white)
    for x0,x1,d in ([(-12.1,12.2,depth),(16.25,24.35,depth)] if after else
                    [(v['x0'],v['x1'],-v['z0']) for v in H['deep']]):
        area((x0,x1,-d,-8.85),white)
    for r in Z.AISLES.values():area(r,'#e7f2f2','none')
    for k,u in units.items():
        if k in ('parts_hall','leg_rig') or after and k in gone:continue
        color=salmon if k in gone else machine_colour(k)
        if k=='hip_galleries':color=mint
        if k.startswith('bench_'):color=blue
        for q in u.rects:area(q,color,dim,.4)
    for q in legstock.values():area(q,blue,ink,.65)
    if after:
        for q in wreck:area(q,grey,dim,.4)
        area(work,'#fff6dc',gold,1.3)
        area(track,mint)
        for k,(q,h) in new.items():area(q,machine_colour(k))
        for k,q in spots:area(q,pink,dim,.6)
        area(rect(*STAND,1.9,1.9),violet)
        map_label(*STAND,'E',12)
        for bed,part,x,z in ready:
            w,h,d=shapes[part]
            area(rect(x,z,w,d),'#dfd8ef',dim,.5)
        for (k,p) in crane_stock:
            x,_,z=pickup_pos(p)
            area(rect(x,z,(p[5]-30)/1000,(p[7]-30)/1000),paper,dim,.5)
    area(Z.KEEP_CLEAR['hangar_spawn'],'none',salmon,1.3)

def hall(after):
    if not after:
        for c in H['columns']:
            r=tuple(c[f] for f in ('x0','x1','z0','z1'))
            color=grey if any(c['families']) else white
            if c['section']=='head':color=pink
            area(r,color,dim,.5)
    else:
        for n in cx:
            for f in 'EWB':
                for j in range(pitches(str(n)+f)):
                    if n==7:continue
                    col=palette.get(COLOURED.get(taken.get((str(n)+f,j)),taken.get((str(n)+f,j))),white)
                    if f=='B':
                        a=cx[n]-1.20+j*.8
                        q=a,a+.8,-depth,.6-depth
                    else:
                        a=cx[n]+(1.425 if f=='E' else -2.025)
                        q=a,a+.6,-start(str(n)+f)-.8-j*.8,-start(str(n)+f)-j*.8
                    area(q,col,dim,.35)
        for n in (8,9):map_label(cx[n],-8.0,n,15)
        area((12.2,16.25,-depth,-8.85),'none',dim,.8)
        map_label(14.225,-15,'7',15,dim)
    for end in H['end_bays']+[bank]:
        area(tuple(end[k] for k in ('x0','x1','z0','z1')),aqua if end==bank else grey)
    for n,x in sorted(cx.items()):
        if n<7:map_label(x,-2.2,n,15)
    map_label(14.1,-4.1,'A',14)
def floor(after):
    top=23
    m=14
    start_svg(1150,1160 if after else 1010,
          '02   /   Upper body workshop' if after else '01   /   Workshop today',
          'Metres   ·   East is right. The robot faces the shelves. All stock has a place from entry.' if after
          else 'The four deep aisles, leg pickup positions and shared drawers are already here.')
    view(36,104,m,-14,-top)
    existing(after)
    hall(after)
    for x,z,txt in [(3.25,13,'R'),(21.8,14,'L'),(13,31.8,'G'),(20.6,3.05,'1–4'),
                    (13,25.8,'Robot'),(-6.9,23.65,'Leg stock')]:
        map_label(x,z,txt,12)
    if after:
        for k,t in [('sockets','S'),('trestles','Q'),('lift','C'),('armour','Clamps'),('lead','Leads'),
                    ('service','Service'),('C0','C0'),('C1','C1'),('P0','P0'),('P1','P1')]:
            map_label(*centre(new[k][0]),t,11)
        for i,z in enumerate([32.4,35.2]):map_label(2.8,z,'B'+str(i),11)
        for z,t in [(29.72,'BP'),(37.55,'CH')]:map_label(-12.55,z,t,10)
        map_label(8.38,7.9,'D',11)
    else:
        for k,t in [('core_store','D'),('chest_store','C'),('backpack_store','B'),('right_arm_store','A2'),
                    ('thigh_plate_stand','T'),('head_top_store','H')]:
            map_label(*centre(bounds(units[k].rects)),t,12)
    x=607
    ruler(x,116,m)
    note(x+174,123,'x → East     /     z ↓ Gantry',14,dim)
    rows=[('1–9','Parts hall','Aisles 4 and 6 go deep; 8 and 9 are new, behind staging.' if after else 'Aisles 1, 2, 3 and 5 are deep today.',grey),
          ('A','Arm cassette','The cassette stays beside the hall.',grey),
          ('1–4','Workbenches','Stands and long holds only, no nests.',blue),
          ('R','Heavy module rig','The hip, core and boosters use it in turn.',aqua),
          ('L','Leg parking','The six blue leg members stay on the west floor.',blue),
          ('G','Gantry','Keep the two lifts, towers and access lanes.',grey)]
    if after:
        rows+=[('C','Chest lift','Keep 8.4 × 7.7 m clear around the pit and flush track.',gold),
               ('S','Socket stand','A folding bench faces the hall, clear of spawn.',gold),
               ('E','Booster stand','Turntable and nose stand take turns here.',violet),
               ('Q','Trestles','The neck, sockets, hatch and booster tops, under the crane.',gold),
               ('D','Core waiting rack','Every finished piece of the core has its place here.',aqua),
               ('CH','Chest beams','C1 takes the large hand pieces, CH the crane-lifted ones.',gold),
               ('BP','Booster pieces','Crane-lifted. The rest are on C0, the six long ones beside it.',violet),
               ('B','Finished groups','Two rows, with work positions at their east ends.',violet),
               ('P','Large booster parts','P0 and P1 face the aisles behind the gantry.',violet)]
    else:
        rows+=[('T','Thigh plates','Their stand moves forward to clear the chest bay.',salmon),
               ('H','Head and shoulder stores','Remove the finished deliveries as loose parts arrive.',salmon),
               ('A2','Right arm delivery','Remove the finished delivery with the arm build.',salmon),
               ('C','Chest delivery','The new beam row replaces the ready chest.',salmon),
               ('D','Core delivery','Remove this stand in the first new slice.',salmon),
               ('B','Backpack delivery','Replace with loose parts and separate supports.',salmon)]
    for i,row in enumerate(rows):map_key(x,172+i*53,*row)
    y=172+len(rows)*53+8
    if after:
        note(x,y,'Shelf columns of 0.80 m',18,ink,'start',True)
        for i,(k,title) in enumerate([('chest','Chest'),('pack','Boosters'),('engine','Leg engines'),('core','Core'),('lower','Foot, hip and legs'),('proto','Ready-made, till replaced')]):
            u=x+(i%2)*224
            v=y+28+34*(i//2)
            block(u,v,17,17,palette[k])
            note(u+25,v+14,title+'  '+str(ceil(need[k]) if k in need else sum(t==k for t in taken.values())),14)
        note(x,y+155,f'{sum(free.values())} free columns are white. Aisle 7 opens with the arms.',14,dim)
        note(x,y+184,'Aisles 4 and 6 go as deep as the others. 8 and 9 are new.',14,dim)
    else:
        note(x,y,'Red marks retiring or moved stock.',15,ink,'start',True)
        note(x,y+28,'Outlined racks include leg and knee reservations.',14,dim)
    finish('after' if after else 'before')


def stages():
    start_svg(1420,815,'04   /   Assembly floor',
          'The build order is chest, core, boosters. The core work area can be implemented independently.')
    for i,(name,title,body) in enumerate([
        ('Chest','Lower the head into the pit.','The four clamps hold plates while they are screwed.'),
        ('Core','Finished pieces wait at D.','Fly the sealed core to the rear of the mounted chest.'),
        ('Boosters','Send bells, frame, right top, left top.','Keep the rider in the left lane during the traverse.')]):
        left=34+i*465
        note(left,129,str(i+1)+'   /   '+name,20,ink,'start',True)
        view(left,158,10.8,-14,-1.)
        block(X(-14),Y(-1),40*10.8,40*10.8,white)
        # Crop only the staging tail above the workshop floor.
        existing(True,True)
        for q in legstock.values():area(q,white,dim,.45)
        if i>0:area(rect(13,25.6,5.98,3.8),gold)
        if i==0:
            area(rect(-7.4,10.,5.98,3.8),gold)
            map_label(-7.4,8.75,'Chest',11)
            path=chestpath
        elif i==1:
            area(rect(3.25,13.255,.94,1.81),aqua)
            map_label(8.38,7.9,'D',11)
            path=corepath
        else:
            area(rect(3.25,13,5.98,1.71),violet)
            area((-1.55,4.45,17.85,19.85),pink)
            area(rect(13,28.46,5.98,1.71),violet)
            path=framepath
        def trace(path,col):
            points=' '.join(f'{X(a):.2f},{Y(c):.2f}' for a,b,c in path)
            svg.append(f'<polyline points="{points}" fill="none" stroke="{col}" stroke-width="2.4" stroke-dasharray="6 3"/>')
            for a,b,c in (path[0],path[-1]):block(X(a)-3,Y(c)-3,6,6,col,'none')
        trace(path,ink)
        if i==2:trace([(4.55,2.3,13),(8.6,high,13),(8.6,high,29.7),(14.9,high,29.7),
                       (14.9,high,29.45),(15.4,high,29.45),(15.4,high,28.2),(15.7,high,28.2),(15.7,high,27.8)],'#be4b33')
        map_label(-7.15,23.55,'Leg racks',11)
        map_label(13,32,'Gantry',11)

        note(left,630,title,16,ink,'start',True)
        note(left,657,body,14,dim)
        ruler(left,688,10.8)
    note(34,758,'Dashed lines show travel above the floor. Red follows the first top around the back of the chest.',15,dim)
    finish('stages')

if __name__=='__main__':
    import csv
    with (HERE/'homes.csv').open('w',newline='') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow('part_no,name,count,box_mm,kg_each,carry,job,aisle_side,front_z,shelf,places,place_from'.split(','))
        for k,p in sorted(parts.items()):
            row=[k,p['name'],p['count'],'x'.join(f'{v:.0f}' for v in p['box']),p['kg'],p['carry']]
            if k in drawers:w.writerow(row+['shared','bank','',drawers[k],1,''])
            elif k in place_of:
                kind,i,ps=place_of[k]
                w.writerow(row+[jobs.job(k,p),ps[0][0],'end wall' if ps[0][0][1]=='B' else round(-start(ps[0][0])-.8*ps[0][1],2),kind,len(ps),ps[0][2]+1+(21 if kind=='m' and i else 0)])
            else:w.writerow(row+['floor',homes[k][0][0],'','crane' if k in hook else 'by hand',len(homes[k]),''])
    # Aisle 6 as the game's generator wants it (DEEP_AISLES), and what the first chest stage takes from it and the floor.
    FIRST=('base','mounts','neck','skeleton')
    first_=[k for k,p in parts.items() if any(b=='chest' and u in FIRST for b,u in p['uses'])]
    aisle={'west':[],'back':[],'east':[]}
    for name,f,j,kind in sorted((b for b in bays if b[1][0]=='6'),key=lambda b:(b[1],b[2])):
        names,also=[None]*sum(r[0] for r in FURNITURE[kind][1]),{}
        for k,(kd,i,ps) in place_of.items():
            here=[n+(21 if kind=='m' and i else 0) for a,b,n in ps if kd==kind and (a,b)==(f,j)]
            if here and (f,j)==ps[0][:2]:names[here[0]]=k
            if here and (len(here)>1 or (f,j)!=ps[0][:2]):also[k]=[n+1 for n in here]
        aisle[{'W':'west','B':'back','E':'east'}[f[1]]].append(dict(z='end wall' if f[1]=='B' else round(-start(f)-.8*j,2),kind=kind,first=sum(k in first_ for k in names if k),families=names,**(dict(also=also) if also else {})))
    # The floor hoist's home: the free spot nearest the lift and the trestles.
    solid=[r for k,rs in features.items() if k!='parts_hall' for r in rs]
    keep=[work,*Z.KEEP_CLEAR.values(),*Z.AISLES.values()]
    spot=min(((hypot(x/10+5.5,z/10-7.),x/10,z/10) for x in range(-110,-22) for z in range(13,235)
              if all(Z.gap(rect(x/10,z/10,1.3,.9),r)>=.75 for r in solid) and not any(Z.overlap(rect(x/10,z/10,1.3,.9),r) for r in keep)),default=None)
    test('a home for the floor hoist',spot is not None,spot)
    floor_=[[k,p[0],*(round(v,2) for v in pickup_pos(p)),*(round(v/1000,2) for v in p[5:])] for k in first_ if k in homes for p in homes[k]]
    (HERE/'aisle-6.json').write_text(json.dumps(dict(first_stage=FIRST,places='m as core_storage.KINDS; all others from the floor up, left to right',
        bank=sorted(k for k in first_ if k in drawers),elsewhere={k:place_of[k][2][0][0] for k in first_ if k in place_of and place_of[k][2][0][0][0]!='6'},
        floor_hoist=spot and spot[1:],bays=aisle,floor=floor_)).replace('}, {"z"','},\n {"z"').replace('], ["CH-','],\n ["CH-')+'\n')
    if '--slice' in sys.argv:
        for name,f,j,kind in bays:
            if name==sys.argv[-1]:
                print(f,'end wall' if f[1]=='B' else round(-start(f)-.8*j,2),kind,' '.join(sorted({k for k,(kd,i,ps) in place_of.items() if kd==kind and any((a,b)==(f,j) for a,b,_ in ps)})))
    if failures:sys.exit('FAIL '+', '.join(failures))
    floor(False)
    floor(True)
    stages()
    print('PASS four drawings')

