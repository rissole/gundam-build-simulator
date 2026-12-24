"""W1. Run with python3 plan.py. All lengths in metres. No sibling checkout needed."""
import json
import math
import runpy
import sys
from pathlib import Path
from html import escape
from collections import Counter
from itertools import combinations, product
from math import ceil, hypot

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
W = json.loads((ROOT/'game/workshop/assets/workshop-layout.json').read_text())['workshop']
H = W['parts_hall']
# Import data and geometry only. The old command line defaults also write old drawings.
F6 = runpy.run_path(str(HERE.parent/'handoff/swarm/F6-storage.py'))
F3, Z, units = (F6[k] for k in ('f3','zones','UNITS'))
failures = []
def test(label, ok, detail):
    print('PASS' if ok else 'FAIL', label, detail)
    if not ok:
        failures.append(label)

# CH1 parts/*.csv snapshot. Recompute these sufficient statistics with this reducer.
def reduce_packet(n,rows):

    families=Counter()
    for r in rows:
        if not r['carry']:continue
        mult={'mounts':4,'sticks':2,'intake':2,'sockets':2}.get(n,1)
        if n=='screens' and r['page'].startswith('s-'):mult=4
        families[r['part_no'],tuple(sorted(map(int,r['size_mm'].split('x')),reverse=True)),r['carry']]+=mult*int(r['count'])
    bins=Counter()
    for (id,(x,y,z),carry),q in families.items():
        if carry=='crane':m='C'
        elif x<=540 and y<=350 and z<=250:m='D'
        elif x<=740 and y<=540 and z<=550:m='S'
        elif x<=1900 and y<=740 and z<=540:m='U'
        elif x<=1900 and y<=1540 and z<=540:m='P'
        elif x<=3140 and y<=1150 and z<=540:m='T'
        else:m='F'
        cap={'D':(540//x)*(350//y)*(250//z),'S':(740//x)*(540//y)*(550//z),'U':540//z,'P':540//z,'T':540//z}.get(m,1)
        if m in 'UPT' and z<=160:bins[m.lower()]+=ceil(q/(160//z))
        else:bins[m]+=ceil(q/cap)
    return (sum(families.values()),len(families),*[bins[m] for m in 'DSUuPpTtCF'])

# Pieces, local families, fitted bins by class, individual crane and oversize pieces.
packets = {
    "backs": (90, 29, 10, 2, 4, 7, 0, 5, 0, 1, 0, 0),
    "base": (215, 53, 28, 2, 0, 18, 0, 0, 0, 0, 27, 0),
    "cage": (173, 60, 30, 1, 0, 25, 0, 5, 0, 0, 0, 1),
    "dock": (237, 70, 53, 1, 2, 13, 0, 0, 0, 0, 2, 7),
    "door": (199, 58, 50, 0, 0, 5, 0, 3, 0, 0, 0, 0),
    "floor": (107, 33, 22, 4, 0, 10, 0, 0, 0, 0, 0, 0),
    "front": (191, 60, 25, 0, 2, 9, 8, 8, 0, 3, 0, 6),
    "hatch": (139, 54, 42, 1, 3, 5, 0, 4, 0, 0, 0, 0),
    "intake": (300, 74, 57, 7, 1, 15, 0, 0, 0, 0, 0, 0),
    "mounts": (132, 19, 19, 0, 0, 0, 0, 0, 0, 0, 0, 0),
    "neck": (80, 33, 18, 4, 0, 7, 0, 3, 0, 0, 1, 0),
    "pedals": (69, 28, 26, 2, 0, 0, 0, 0, 0, 0, 0, 0),
    "screens": (417, 36, 23, 1, 0, 15, 0, 0, 0, 0, 0, 0),
    "seat": (171, 71, 64, 7, 1, 0, 0, 0, 0, 0, 0, 0),
    "skeleton": (274, 61, 39, 12, 2, 11, 0, 0, 0, 1, 7, 0),
    "sockets": (284, 62, 43, 22, 6, 3, 0, 0, 0, 0, 8, 2),
    "sticks": (150, 45, 45, 0, 0, 0, 0, 0, 0, 0, 0, 0),
    "top": (110, 30, 14, 1, 2, 9, 2, 1, 0, 3, 0, 1),
    "wheels": (140, 44, 44, 0, 0, 0, 0, 0, 0, 0, 0, 0),
}
# P3 core-components.csv quantity histogram, all categories including captive hardware.
core = {1: 66, 2: 12, 3: 9, 4: 27, 5: 2, 6: 3, 8: 14, 9: 3, 10: 2, 11: 1, 12: 3, 16: 2, 18: 1, 21: 1, 24: 1, 34: 1, 36: 1, 38: 2, 62: 1}
groups = {
    '4E': 'base skeleton dock neck', '4W': 'backs front top sockets',
    '3W': 'cage door intake hatch', '3E': 'mounts pedals sticks floor seat screens wheels'}
def total(names):
    return [sum(a) for a in zip(*(packets[n] for n in names.split()))]

def columns(row):
    _,_,d,s,u,v,p,b,t,h,_,_ = row
    return ceil(d/12),ceil(s/3),u+ceil(v/3),p+ceil(b/3),t+ceil(h/3)

def width(mod):
    return sum(a*b for a,b in zip(mod,(1,1,1,2,4)))

def grow(mod,f):
    return tuple(ceil(a*f) for a in mod)

def show(name,mod,f=1.3):
    large = grow(mod,f)
    print(name,'D S U P T',*mod,'=',width(mod),'reserve',*large,'=',width(large))
    return width(large)

ch = total(' '.join(groups.values()))
test('CH1',ch[0]==3478 and len(packets)==19,ch)
test('P3',sum(core.values())==152 and sum(q*n for q,n in core.items())==762,core)
raw = {k:columns(total(v)) for k,v in groups.items()}
estimates={}
demand = {k:show(k,m,1.10*1.30) for k,m in raw.items()}
base = [sum(row) for row in zip(*raw.values())]
need = F6['NEED']
# Two engines, eight shells, two each of fans, noses, fins, covers and bells.
bp_groups = 2+4+4+2+2+2+2+2
for name,scale in [('backpack',max(bp_groups/len(packets),need['backpack']/need['chest'])),
                   ('arms',need['arms']/need['chest']),('head',need['head']/need['chest'])]:
    print(name,'estimated pieces',ceil(ch[0]*scale))
    estimates[name]=grow(base,scale)
    demand[name]=show(name,estimates[name])
# Six 1.6 m members, two tubes, three posts, six bars, two discs,
# four quarters, four reels, two ends and a contact. Reserve one bin per piece.
bigcore = 6+2+3+6+2+4+4+2+1
estimates['core']=(ceil(125/12),3+6,2+6,6+2+4+4+2+1,0)
demand['core']=show('core',estimates['core'])
test('core allowance',bigcore+125>=152,(bigcore,125))
print('chest',base,width(base),sum(demand[k] for k in groups))
# Existing sides kept. Put end stock on the same aisle at the far wall.
num = {s['id']:s['n'] for s in H['sections']}
old = Counter()
oldtype = Counter()
for c in H['columns']:
    n = num[c['section']]
    if n==6 or any(f and f.startswith(('CH-','BP-')) for f in c['families']):
        continue
    w = {'X':3,'L':2,'P':2}.get(c['type'],1)
    old[n]+=w
    oldtype[n,c['type']]+=1
print('fixed stock',sorted(old.items()),'by type',sorted(oldtype.items()))
test('deep leg runs',old[1]<=53 and old[5]<=53 and all(old[n]<=21 for n in (2,3,4)),sum(old.values()))

# Each side has 26 pitches per new tier. No bay crosses a tier break.
# Pack fours before pairs before singles. Even lengths avoid lost pitches.
limits = {'4E':130,'4W':130,'3E':54,'3W':70,'core':104,'backpack':208+76+60,
          'arms':260,'head':104}
for k,n in limits.items():
    test(k,demand[k]<=n,f'{demand[k]}/{n}')
test('lower reserve',min(2*10-ceil(old[n]*.3) for n in (1,5))>=0,
     [ceil(old[n]*.3) for n in (1,5)])
reserved = [grow(m,1.43) for m in raw.values()]+[grow(m,1.3) for m in estimates.values()]
for label,items in [('normal',[base,*estimates.values()]),('reserved',reserved)]:
    mods=tuple(map(sum,zip(*items)))
    test(label+' modules',width(mods)==(sum(demand.values()) if label=='reserved' else 745),
         f'{mods} = {width(mods)} columns, {mods[0]*12} drawers')
# Give every reserved bay a side. Each tier has an even length, so pack
# long and double bays first with pairs and singles filling the ends.
faces={k:grow(m,1.43) for k,m in raw.items()}
faces['1E']=(15,12,11,0,0)
faces['1W']=(0,0,0,25,0)
faces['2E']=(30,13,40,11,3)
faces['2W']=(29,13,40,10,3)
faces['6E']=(11,5,14,4,1)
faces['6W']=(10,5,14,4,2)
boost={'3E':(30,6,16,4,2),'3W':(20,6,14,4,2),
       '5E':(14,11,37,11,2),'5W':(13,11,37,10,1)}
for k,v in boost.items():
    faces[k]=tuple(map(sum,zip(faces.get(k,(0,)*5),v)))
space={str(n)+s:26*h for n,h in enumerate([2,5,5,5,4,2],1) for s in 'EW'}
test('all bays allocated',tuple(map(sum,zip(*faces.values())))==mods and
     all(width(faces[k])<=space[k] for k in space),
     {k:space[k]-width(faces[k]) for k in space})
print('upper total',sum(demand.values()),sum(limits.values()),'before reserve',
      width(base)+sum(map(width,estimates.values())))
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
# Permanent beds. Keep floor layout separate from the working envelopes.
lift = rect(-7.4,10.4,3.3,2.6)
work = (-11.6,-3.2,5.3,13.)
track = rect(-7.4,7.3,1.2,3.6)
new = {'lift':(lift,1.0),'sockets':(rect(-4.25,3.15,1.8,2.8),2.4),
       'thigh L':(rect(-10.05,3.15,1.25,2.76),2.96),
       'thigh R':(rect(-8.0,3.15,1.25,2.76),2.96),
       'armour':((-8.65,-3.35,14.,15.6),3.9),
       'door':(rect(4.25,16.85,1.1,.55),1.3)}
for i,z in enumerate((17.15,19.25)):
    new[f'leads {i}']=((-8.65,-3.35,z-.55,z+.55),2.1)
for i,z in enumerate((21.35,23.45,25.55)):
    new[f'beam {i}']=((-11.15,-3.35,z-.60,z+.60),3.2)
for i,(z,d) in enumerate(((28.,1.90),(31.,1.90),(34.,1.9),(37.,1.85))):
    for a,b,side in [(-11.15,-3.35,'W'),(-2.25,2.25,'E')]:
        new[f'B{side}{i}']=((a,b,z-d/2,z+d/2),3.2)
# Future panels. Reserve contiguous rows by family, including +30%.
rows = {}
for label,old_area in [('arms',20),('pauldrons',14),('head',7)]:
    target = old_area*width(base)/need['chest']*1.3
    per = 35*1.2*.8
    n = ceil(target/per)
    test(label+' edge m2',per*n>=target,f'{target:.2f}/{per*n:.2f}')
    for i in range(n):
        z = 40.4+2.4*len(rows)
        rows[f'{label} {i}']=((-11.,24.,z-.6,z+.6),3.6)
new.update(rows)
END = z+2.
posts = [rect(x,p,.8,.8) for x in W['crane']['runways'] for p in (49.,END-1.85)]
# Front thigh frame at the column as in F6.
new['thigh fronts']=((20.76,25.08,19.4,20.4),3.)
# The armour stand uses four individual vertical slots transverse to x.
test('armour allowance',4*.36*1.30<=5.30 and 1.50+.10<=1.60,
     'four 0.36 pitches, upright 3.8 x 1.5 max, estimated')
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
            pieces.append((k,(-12.1,12.2,-30.45,-.6)))
        else:
            pieces.extend((k,q) for q in u.rects)
    if after:
        pieces.extend((k,q) for k,(q,h) in new.items())
        pieces.extend(('column',q) for q in posts)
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
    return len(roots),len(tight),[(pieces[i][0],pieces[j][0]) for i,j in tight]
wreck = [(-13.77,-11.05,16.78,18.42),(-11.63,-11.43,16.4,18.91),(-13.55,-13.3,18.3,18.82)]
print('before coarse count',census(False)[:2])
islands,gaps,pairs=census(True)
test('parked islands / gaps',islands<=85 and gaps<=25,(islands,gaps,pairs[:6]))
active=census(True,False)[:2]
test('leg rig out',active[0]<=85 and active[1]<=25,active)
test('remaining lower reserve',limits['arms']-demand['arms']>=ceil(.3*old[2]) and
     limits['4E']-demand['4E']>=ceil(.3*old[3])+ceil(.3*old[4]),
     [ceil(.3*old[n]) for n in (2,3,4)])
features={k:u.rects for k,u in units.items() if k not in gone}
features.update({k:[q] for k,(q,h) in new.items()})
features['posts']=posts
close=[]
for k,(q,h) in new.items():
    for l,rs in features.items():
        if k==l or (k=='thigh fronts' and l=='crane_columns'):continue
        g=min(Z.gap(q,r) for r in rs)
        if g<.75-1e-6:close.append((k,l,round(g,3)))
test('new passages',not close,close[:10] or '>= 0.75')
test('work zone',all(Z.gap(work,r)>0 for k,rs in features.items() if k!='lift' for r in rs),
     (work,END,len(rows)))

# Pitch includes 140 mm between adjacent picks. Longest dimension upright.
beam = [[.10]*5+[.03]*2+[.08]*4+[.24]*6+[.11]*4+[.04]*4+[.04,.02],
        [.22]*2+[.41]+[.24]*2+[.11]*2+[.064]*2+[.44],
        [.374,.14,.184,.184]*2]
# Split the base run between rows to leave empty slots, in build order.
cut = [beam[0][:20],beam[0][20:]+beam[1],beam[2]]
test('crane picks',sum(map(len,cut))==ch[-2] and
     max(sum(a)+.14*len(a) for a in cut)<=7.8 and
     sum(sum(a)+.14*len(a) for a in cut)*1.43<=3*7.8,
     [round(sum(a)+.14*len(a),3) for a in cut])
# 8 leads on drums, 9 deep solids (six front, two rings and one top).
# The six fronts go in the lead beds with the drums, the rings in sockets.
test('odd hand parts',8+9==ch[-1] and 8*.42+7*.82<=10.6 and 2*.78<=1.8,
     (8*.42+7*.82,10.6,2*.78))
test('hand reserve',1.43*(8*.42+7*.82+2*.78)<=10.6+1.8+7.8-sum(cut[2])-.14*len(cut[2]),
     'unused beam 2 slots')
# B stands with separate lifting cells. Format width, height, depth (including pad allowance below).
cells = {'W0':['engine']*2+['fan']*2,'E0':['fin']*2,
         'W1':['shell']*6,'E1':['shell']*2+['cover']*2,
         'W2':['nose']*2,'E2':[], 'W3':['bells'],'E3':[]}
shapes = dict(engine=(1.2,2.4,1.2),fan=(1.25,1.25,1.2),fin=(.55,2.3,1.1),
              shell=(.8,2,1.8),cover=(.65,2.,1.25),nose=(1.7,2.2,1.9),
              bells=(4.41,2.87,1.73))
used=free=0
picks=[]
for key,parts in cells.items():
    a,b,c,d=new['B'+key][0]
    cur=a
    for part in parts:
        w,h,t=shapes[part]
        assert t<=d-c+.001 and h+.15<=3.2
        picks.append((key,part,(cur+.10+w/2,.15,(c+d)/2)))
        cur+=w+.20
    assert cur<=b+.001
    used+=cur-a
    free+=b-cur
test('booster floor',len(picks)+1==bp_groups and free>=used*.3,(round(used,2),round(free,2)))
# F3 world solids, including posts, lifts and decks. Release the upper wings and rope
# booms. Bound their parked positions at the two sides and the rear walkway edge.
fixed = [(k,b) for k,b in F3.solids(tuple(gone)+('left_pauldron_store','right_pauldron_store','arm_park_pedestal')) if k not in gone and
         not k.startswith(('wall_z39','wing_left_20.6/','wing_right_20.6/','rope_boom_rear_'))]
fixed += [('rear wall',(-14,26,0,25,END,END+.3)),
          ('roof',(-14,26,23.,25.,-8,END)),
          ('open leaf L',(4.8,5.3,20.4,22.4,15.8,24.6)),
          ('open leaf R',(20.7,21.2,20.4,22.4,15.8,24.6)),
          ('stowed booms',(10.4,15.6,21.7,21.9,30.22,30.4))]
fixed += [('post',box(r,23.2)) for r in posts]
fixed += [(k,box(q,h)) for k,(q,h) in new.items()]
fixed += [('hip rig',box(bounds(units['heavy_module_rig'].rects),2.08)),
          ('hip stocks',box(bounds(units['socket_stands'].rects),1.4)),
          ('upper waist',(10.6,15.4,9.5,12.7,24.8,27.4))]
def load(w,h,d,x=0,y=0,z=0):
    return box(rect(x,z,w,d),h,y)
def sweep(path,loads,skip=(),extra=()):
    # Exact Minkowski sum for axis-aligned legs. Include the hoist line to the bridge.
    best=(float('inf'),'')
    for a,b in zip(path,path[1:]):
        assert sum(abs(i-j)>1e-6 for i,j in zip(a,b))<=1,(a,b)
        for j,q in enumerate(loads+[load(.18,22.6-min(a[1],b[1]),.18)]):
            hull=tuple(v+(min if i%2==0 else max)(a[i//2],b[i//2]) for i,v in enumerate(q))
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
def pickup(key,x,y,z,end,w,h,d):
    a,b,c,e=new[key][0]
    return [sweep(via((u,.15,(c+e)/2),x,y,z,end),[load(w,h,d)],(key,'lift','hip rig'))
            for u in (a+.1+w/2,b-.1-w/2)]
report('chest stock',[r for i in range(3) for r in pickup('beam '+str(i),-7.4,6,10.4,1.2,.44,3.06,.94)])
report('armour',[r for k in ('armour','sockets') for r in
                 (pickup(k,-7.4,6,10.4,1.2,1.5,3.8,1.5) if k=='armour'
                  else pickup(k,-7.4,6,10.4,1.2,1.5,2.4,1.6))])
def feed(part,p,key):
    x,z=3.25,13.
    # Behind the left lift, then down the west lane, cross at z13.
    path = [p,(p[0],7,p[2]),(-6,7,p[2]),(-6,7,z),(x,7,z),(x,2.3,z)]
    return sweep(path,[load(*shapes[part])],('B'+key,'hip rig'))
report('booster feed',[feed(part,p,key) for key,part,p in picks])
# Transport a chest with its lowest point at 13.1 until the locating stroke.
seat=W['robot']['chest_seat']
chest=load(5.98,4.32,3.8,z=-.4)
report('chest',[sweep([(-7.4,1.2,10.4),(-7.4,13.1,10.4),(13,13.1,10.4),
                        (13,13.1,26),seat],[chest,load(1.2,2.05,1.2,3.95,1.5)],('lift','upper waist'))])
mounted=('back of chest',(10.01,15.99,12.7,17.02,23.7,27.50))
# Nose points toward decreasing z. Model core with the F3 saddle envelope and yoke.
corepath=[(3.25,1.3,13.255),(3.25,1.44,13.255),(3.25,18,13.255),
          (13,18,13.255),(13,18,28.8),(13,13.35,28.8),(13,13.35,28.55)]
report('core',[sweep(corepath,[load(.94,.94,1.81,y=-.47), load(1.2,.4,1.6,y=.58),
                               load(1.2,2.05,1.2,3.75,0,-1.6)],
                     ('hip rig',),[mounted])])
# Approach above the chest. Bell cradle bottoms rest on
# hip arms at 9.57 robot height, i.e. 10.97 world. Exclude only mating supports.
bellroute=[(3.25,2.3,13),(3.25,17.2,13),(13,17.2,13),(13,17.2,29.25),
           (13,10.97,29.25)]
report('bell pair',[sweep(bellroute,[load(4.41,2.87,1.73),load(1.2,2.05,1.2,-3.55)],
                          ('gantry_arm_l','gantry_arm_r'),[mounted])])
framepath=[(3.25,2.3,13),(3.25,17.2,13),(13,17.2,13),(13,17.2,28.5),
           (13,12.1,28.5),(13,12.1,28.46)]
report('frame',[sweep(framepath,[load(5.98,3.04,1.71),load(2.4,2.05,4.3,-4.4,0,-.35)],
                       (),[mounted])])
# Tip one top at a time toward +z from a toe at 10.85, then centre
# the upright load and yaw it. Circular bounds enclose all intermediate angles.
radius=hypot(4.3,1.8)
yaw=hypot(1.9,1.8)
for x in (4.55,1.95):
    other=[('waiting top',load(1.9,1.8,4.3,1.95,2.30,13.))] if x==4.55 else []
    pivot=load(1.9,radius,2*radius,x,2.3,10.85)
    rotate=load(yaw,4.3,yaw,x,2.3,13)
    # The head turns over a dedicated insert, away from the galleries.
    near=min((F3.distance(b,o),k) for b in (pivot,rotate) for k,o in fixed+other)
    test('pivot %.2f'%x,near[0]>=.10,near)
# Tops already yawed, rider remains world-aligned. BP1 gives the seat offsets
# but not a vertical datum for the foot. Infer it from the 20.40 underside.
high=20.4-.06-4.28
# Keep the full 410 mm rise, fit the uppermost 60 mm of trim after landing.
for side,x in [('R',4.55),('L',1.95)]:
    path=[(x,2.3,13),(x,high,13),(8.6,high,13),(8.6,high,29.7 if side=='R' else 27.8)]
    if side=='R':path.extend([(14.9,high,29.7),(14.9,high,29.45),(15.4,high,29.45),
                              (15.4,high,28.2),(15.7,high,28.2)])
    else:path.append((10.3,high,27.8))
    x,y,z=path[-1]
    path += [(x,y,27.8),(x,y-.41,27.8)]
    report('top '+side,[sweep(path,[load(2.59,4.22,2.),load(1.2,2.05,1.2,0,1.5,-3.5)])])
    # Check the clear part of the approach against the fitted chest, then
    # the platform alone for the whole path. The final nest needs BP geometry.
    report(side+' approach',[sweep(path[:4],[load(2.59,4.22,2.)],(),[mounted]),
                              sweep(path,[load(1.2,2.05,1.2,0,1.5,-3.5)],(),[mounted])])

# Required relief from BP1 local measurements, independent of room AABBs.
for part,gain,gap in [('top crown',.06,.06),('engine waist',.04,.07),('top inner edge',.03,.08)]:
    test('target only '+part,gap+gain>=.1,f'{gap:.2f} + {gain:.2f} = {gap+gain:.2f}')
# Return yoke to the bridge after withdrawal from the dock.
report('yoke',[sweep([(13,13.93,28.55),(13,19.,28.55),(13,19.,18.),
                      (8.4,19.,18.),(8.4,20.,18.)],[load(1.2,.4,1.6)],(),[mounted])])
# In-plane paths from slot via the aisle picker to the operator. Half-width
# .375 includes walking allowance. No speed claim or cargo turning test.
cx={s['n']:s['cx'] for s in H['sections']}
def walk(name,n,pts,depth=11.05):
    path=[(cx[n],-3.05),(cx[n],.25)]+pts
    nearest=(1e6,'')
    length=1.05 # from bin front to the riding position
    for (a,b),(c,d) in zip(path,path[1:]):
        assert a==c or b==d
        q=min(a,c),max(a,c),min(b,d),max(b,d)
        length+=hypot(c-a,d-b)
        nearest=min(nearest,min((Z.gap(q,r),k) for k,rs in features.items()
                    if k not in ('leg_rig','parts_hall') for r in rs))
    test(name,nearest[0]>=.375-1e-6,f'{2*length:.2f} m return + {2*(depth-3.05):.1f} m riding, {nearest}')
for n in (3,4,5,6):
    walk('lift' if n in (3,4) else 'module',n,
         [(-6.,.25),(-6.,6.6)] if n in (3,4) else [(-2.65,.25),(-2.65,10.5),(3.25,10.5)])
walk('booster fasteners',3,[(3.25,.25),(3.25,2.8),(4.45,2.8),(4.45,6.1),(3.25,6.1),(3.25,10.5)])
walk('core bench',1,[(10.175,.75),(17.35,.75),(17.35,3.05),(19.3,3.05)])
walk('core rig',1,[(7.8,.25),(7.8,10.5),(3.25,10.5)])
walk('arm cassette',2,[(12.65,.25),(12.65,-4.)])
test('heart approach',4.-2.15>=.85,f'{4.-2.15:.2f} at bench 2')
test('tier carriage',2.85-2.55>=.2 and 4.0-3.14>=.2 and 12.4-4*2.45-2.1>=.2,
     '0.15 sides, 0.43 ends, 0.50 roof')
# Check that floor stock can leave rear rows without crossing gantry structure.
# Common transfer stops at a clear hook handoff above z13 for later builds.
future=[]
for key,(q,h) in rows.items():
    for x in (-9.9,22.9):
        a=centre(q)[1]
        future.append(sweep([(x,.15,a),(x,6.,a),(-6.,6.,a),(-6.,6.,13.)],
                            [load(2.,3.45,1.)],(key,)))
report('later armour to west lane',future)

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
def start(w,h,title,subtitle):
    global svg
    svg=[f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}">',
         '<title>'+escape(title)+'</title>']
    block(0,0,w,h,paper,'none')
    note(32,43,title,27,ink,'start',True)
    note(33,71,subtitle,15,dim)
def finish(name):
    (HERE/(name+'.svg')).write_text('\n'.join(svg+['</svg>','']))
def block(x,y,w,h,color,edge=ink,t=.85):
    svg.append(f'<rect x="{x:.2f}" y="{y:.2f}" width="{w:.2f}" height="{h:.2f}" fill="{color}" stroke="{edge}" stroke-width="{t}"/>')
def note(x,y,s,size=13,color=ink,align='start',bold=False):
    svg.append(f'<text x="{x:.2f}" y="{y:.2f}" text-anchor="{align}" font-family="Arial, sans-serif" font-size="{size}" font-weight="{700 if bold else 400}" fill="{color}">{escape(str(s))}</text>')
def line(x,y,u,v,color=dim,t=1):
    svg.append(f'<line x1="{x:.2f}" y1="{y:.2f}" x2="{u:.2f}" y2="{v:.2f}" stroke="{color}" stroke-width="{t}"/>')
def view(x0,y0,m,xmin,zmin):
    global X,Y,M
    M=m
    X=lambda x:x0+(x-xmin)*m
    Y=lambda z:y0+(z-zmin)*m
def area(q,color,edge=ink,t=.8):
    a,b,c,d=q
    block(X(a),Y(c),(b-a)*M,(d-c)*M,color,edge,t)
def label(x,z,s,size=12,col=ink):
    note(X(x),Y(z)+size*.33,s,size,col,'middle',True)
def ruler(x,y,m):
    for i in range(5):block(x+i*m,y,m,6,ink if i%2==0 else white)
    note(x+m*5+10,y+8,'5 m',13)
def key(x,y,code,title,sub,color):
    block(x,y-16,36,25,color,'none')
    note(x+18,y+2,code,13,ink,'middle',True)
    note(x+47,y+1,title,15,ink,'start',True)
    note(x+47,y+21,sub,13,dim)
def machines(after,short=False):
    for k,u in units.items():
        if (after and k in gone) or k in ('parts_hall','leg_rig','orientation_wreck'): continue
        if short and k in ('arm_cassette','right_foot_store','pallet_rest','right_lift','leg_rig_parked','crane_columns','headstock','bench_1','bench_2','bench_3','bench_4','cylinder_kit_cart','barrel_rack','foot_jig_panel','gantry_access'):continue
        for q in u.rects:
            area(q,grey,dim,.55)
    if after:
        for q in wreck:area(q,grey)
    for q in units['orientation_wreck'].rects:area(q,grey,dim,.5)
    for k,n in [('foot_jig','F'),('heavy_module_rig','M'),('leg_rig_parked','L'),
                ('arm_cassette','A'),('gantry','G')]:
        if short and k in ('leg_rig_parked','arm_cassette','heavy_module_rig'): continue
        x,z=centre(bounds(units[k].rects))
        area(rect(x,z,1.23,1.23),ink,'none')
        label(x,z,n,12,white)
    area(rect(13,26,5.98,3.8),'none',dim,1.4)
    label(13,26,'Robot',12)
def storage(short=False):
    for k,(q,h) in new.items():
        if short and (k in rows or k=='thigh fronts'):continue
        if k in rows:color=violet
        elif k.startswith('B'):color=gold
        elif k=='door':color=salmon
        elif k.startswith('thigh'):color=grey
        else:color=mint
        area(q,color)
        x,z=centre(q)
        if k in rows: text=k.split()[0].title()
        elif k.startswith('B'): text=k[1:]
        else:text={'lift':'Pit','sockets':'S','armour':'Armour','thigh L':'T','thigh R':'T',
                   'thigh fronts':'Thigh','door':'','leads 0':'Leads','leads 1':'Panels'}.get(k,k.title())
        if text:label(x,z,text,11 if not short else 10)
    area(track,aqua)
    area(work,'none','#198775',1.7)
    if not short:
        for p in posts:area(p,dim)
def floor(after):
    zmin=-30.45 if after else -21.65
    m=15 if after else 19
    end=END if after else 38.85
    h=math.ceil((end-zmin)*m)+165
    xk=65+40*m+42
    start(xk+368,h,'02   /   Upper body workshop' if after else '01   /   Existing workshop',
          'Floor plan    /    metres    /    east to the right    /    gantry toward increasing z    /    leg rig parked')
    view(65,108,m,-14,zmin)
    area((-13.85,25.85,-8.85,end),white)
    for z in range(-30 if after else -20,int(end)+1,5):
        note(54,Y(z)+4,str(z),12,dim,'end')
        if z>=-8:line(X(-13.85),Y(z),X(25.85),Y(z),'#e2e8e9')
    for x in range(-10,26,5):
        note(X(x),Y(end)+22,str(x),12,dim,'middle')
    for q in Z.AISLES.values():area(q,'#e2f5ef','none')
    if after:area((-12.1,12.2,zmin,-8.85),'#effbf7')
    else:
        for a in H['deep']:area((a['x0'],a['x1'],a['z0'],a['z1']),white)
    for u in H['units']:
        if not after or ('_back' not in u['id'] and u.get('joins') is None):
            area(tuple(u[k] for k in ('x0','x1','z0','z1')),grey)
    for n,x in cx.items():
        if after:
            for s in (-1,1):
                a=x+s*1.725
                area((a-.3,a+.3,zmin,-8.85),aqua)
            area((x-1.425,x+1.425,zmin,zmin+.6),aqua)
            area(rect(x,-3.05,2.55,4.),mint,dim)
            for j,word in enumerate({1:['Core'],2:['Arms'],3:['Cab','Boost'],4:['Hull'],5:['Boost'],6:['Head']}[n]):
                label(x,-18+j*1.3,word,11)
        label(x,-6.1,str(n),15)
    machines(after)
    if after:storage()
    else:
        for k,s in [('chest','Chest'),('core','Core'),('backpack','Pack')]:
            x,_,z=W[k+'_storage']['position']
            area(rect(x,z,5.3 if k=='chest' else 3.,2.5),gold)
            label(x,z,s)
        for stand in H['stands']:area(rect(stand['x'],stand['z'],1.2,1.3),violet)
        for k in gone:
            if k.startswith('head_') or k=='thigh_plate_stand':area(bounds(units[k].rects),violet)
    ruler(xk,115,m)
    for j,(code,title,sub) in enumerate([
        ('F','Foot jig','Unchanged east bay'),('M','Heavy module rig','Core, then booster inserts'),
        ('L','Leg rig','Parked east of the work lane'),('G','Gantry','Robot centre at (13, 26)'),
        ('A','Arm cassette','Kept for the arm build')]):
        key(xk,183+61*j,code,title,sub,grey)
    extra = [('1–6','Parts hall','Fixed stock, moving pick decks',aqua),
             ('T','Thigh stands','Pair by the mouth of aisle 6',grey),
             ('S','Shoulder parts','Sockets and side covers',mint),
             ('Pit','Chest lift','3.6 m flush track toward stock',mint),
             ('0–2','Beam beds','Crane picks in build order',mint),
             ('W0','Engines and fans','E0 holds fins',gold),('W1','Six shells','E1 holds two shells and covers',gold),
             ('W2','Two noses','E2 held for growth',gold),('W3','Bells on cradles','E3 held for growth',gold),
             ('+','Later armour','Nine open rows beyond z 39',violet)] if after else [
             ('1, 5','Deep aisles','Existing limit at z −21.65',grey),
             ('2–4','Short aisles','Aisle 6 also ends at z −8.85',grey),
             ('','Loose stores','Head, shoulders and thigh plates',violet),
             ('','Ready-made loads','Delivery positions, indicative sizes',gold)]
    for j,(code,title,sub,col) in enumerate(extra):key(xk,520+j*62,code,title,sub,col)
    note(xk,h-97,'Coordinates along left and bottom edges',14,dim)
    note(xk,h-69,'0.8 m per shelf column',14,dim)
    finish('after' if after else 'before')
floor(False)
floor(True)
def section():
    start(1200,960,'03   /   Picking and lifting','Vertical sections    /    same horizontal and vertical scale within each cut    /    heights in metres')
    def axes(z0,z1,y0,y1,x,y,s):
        view(x,y,s,z0,-y1)
        for h in range(y0,y1+1,2):
            note(x-13,Y(-h)+4,str(h),12,dim,'end')
            line(x,Y(-h),X(z1),Y(-h),'#d7dfe1')
        for z in range(z0,z1+1,2):note(X(z),Y(-y0)+21,str(z),12,dim,'middle')
        line(x,Y(0),X(z1),Y(0),ink,2)
    note(60,114,'A    /    Aisle 4, looking east',18,ink,'start',True)
    axes(-32,2,0,13,62,136,30)
    for i in range(5):
        y=2.45*i
        area((-29.85,-9.05,-y-2.1,-y),mint)
        for j in range(1,26):
            z=-9.05-.8*j
            line(X(z),Y(-y),X(z),Y(-y-2.1),'#87b8af',.6)
    area((-30.65,-30.45,-12.6,0),dim)
    area((-30.65,-8.85,-12.6,-12.4),dim)
    area((-9.15,-8.85,-13,-3.2),dim)
    area((-8.25,-1.05,-2.1,0),grey)
    label(-4.65,-1.1,'Hip stock')
    area((-21,-17,-7.35,-7.15),salmon)
    area((-20.5,-20.05,-9.15,-7.35),ink)
    area((-20,-17.35,-7.85,-7.35),gold)
    area((-5.05,-1.05,-.18,0),salmon)
    label(-4.5,-11,'12.4 m clear')
    label(-4.5,-9,'Five fixed tiers')
    label(-4.5,-7,'2.45 m pitch')
    label(-4.5,-5,'3.2 m opening')
    note(61,590,'The pick deck travels at floor level through the opening. It rises only when all four metres are inside the high bay.',15,dim)
    note(60,641,'B    /    Chest lift, looking east',18,ink,'start',True)
    axes(4,16,-4,6,62,667,24)
    area((9.1,11.7,0,3.5),grey)
    area((9.5,11.3,-.75,3.1),aqua)
    area((9.1,11.7,-1,-.75),ink)
    area((5.5,9.1,-.10,0),gold)
    area((8.1,11.9,-5.32,-1),mint)
    label(10,-3.15,'Chest')
    label(7.1,-.72,'Track',11)
    note(382,715,'Pit depth 3.5 m',14,dim)
    note(382,740,'Raised head 1 m',14,dim)
    note(382,765,'Both estimated',14,dim)
    note(600,641,'C    /    Right top, last approach',18,ink,'start',True)
    axes(22,34,12,22,605,667,24)
    area((23.7,27.5,-17.02,-12.7),mint)
    area((28.45,30.45,-20.28,-16.06),gold)
    area((25.35,26.55,-19.61,-17.56),salmon)
    area((27.7,29.2,-20.6,-20.4),ink)
    area((30.6,31.4,-20.4,-20.2),ink)
    label(25.6,-14.65,'Chest')
    label(29.45,-18.1,'Top')
    note(927,710,'Trim fitted after landing',14,dim)
    note(927,738,'120 mm below corner',14,dim)
    note(927,766,'150 mm to rear support',14,dim)
    note(927,794,'Rider in red',14,dim)
    note(927,822,'Fit at seat still open',14,dim)
    finish('section')
def stages():
    start(1530,943,'04   /   Assembly sequence','Working floor    /    one scale across all three stages    /    outlines show the load above its station')
    for i,(title,detail) in enumerate([('Chest','Build on the pit and fly to the waist.'),
                                      ('Core','Move the door from its post to the rig.'),
                                      ('Boosters','Bell pair, frame, right top, left top.')]):
        left=38+500*i
        note(left,122,'0'+str(i+1)+'    '+title,21,ink,'start',True)
        note(left,151,detail,15,dim)
        view(left,174,13.0,-14,0)
        area((-14,21.,0,38.85),white)
        machines(True,True)
        storage(True)
        if i==0:
            label(3.25,10.7,'Rig')
            area(rect(-7.4,10.4,5.98,3.8),aqua)
            label(-7.4,10.4,'Chest')
        else:
            area(rect(13,25.6,5.98,3.8),aqua)
            label(13,25.6,'Chest')
        if i==1:
            area(rect(3.25,13.255,.94,1.81),salmon)
            label(3.25,10.7,'Core')
            area(new['door'][0],salmon)
            label(4.25,18.12,'Door')
        if i==2:
            area(rect(3.25,13.6,5.98,1.71),grey,'none')
            area(rect(3.25,13,5.98,1.71),gold)
            label(3.25,13,'Frame')
            area(rect(13,29.25,4.41,1.73),gold)
            label(13,29.25,'Bells',10)
            area(rect(8.6,28.15,2.4,4.3),salmon)
            label(8.6,28.15,'Ride',10)
            area(rect(13,28.46,5.98,1.71),'none',ink,1.5)
        for n in (1,2,3,4,5,6):label(cx[n],.69,n,10)
        ruler(left,712,13.)
        if i==2:
            note(left+125,718,'Then',12,dim)
            for offset in (201,235):
                block(left+offset,691,1.9*13,4.3*13,gold)
            note(left+280,718,'Tops on pivot feet',13,ink)
        for j,txt in enumerate([
            ('S holds sockets and covers.','Back, front and roof plates share one stand.','The core rig is free.'),
            ('Cover the empty pit and keep the track flush.','Build the heart at bench 2, east of this view.','The empty yoke returns to the bridge.'),
            ('The frame ride clears before either top flies.','Change to the two pivot feet on the same rig.','Both tops enter on the left of the robot.')][i]):
            note(left,827+j*26,txt,15,dim)
    finish('stages')
section()
stages()
print('FAIL' if failures else 'PASS','W1',len(failures),'failed checks',*failures)
sys.exit(bool(failures))
