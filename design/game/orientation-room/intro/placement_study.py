#!/usr/bin/env python3
"""Regenerate placement-study.md and placement-study.svg with Python 3.9+."""
import sys
from html import escape
from math import atan, degrees, dist, hypot, radians, tan
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.dont_write_bytecode = True
sys.path.insert(0, str(HERE.parent))
import study as s  # loads workshop-layout.json and crane-hook-ride/routes.json
from study import box, hull, grow, gap, center, union, nearest, shift, add, blocker, angles, fmt

w = s.w
o = w['orientation']
st = o['stair']
H, SX, R = s.H, s.SX, s.BODY/2
assert st['going'] == s.TREAD and st['rise'] == s.RISE and st['risers'] == s.N
assert o['balcony']['floor'] == H and st['landing'] == [s.MID, s.LOW, H/2]
HEAD = o['balcony']['deck'][3]
DZ = HEAD - o['balcony']['extension'][3]
MID, LOW, TOE, END = [z+DZ for z in (s.MID, s.LOW, s.TOE, st['runout'])]
X0, X1 = st['x0'], st['x1']
pad = (X0, 0, TOE, X1, 2.1, END)
old_pad = shift(pad, (0, 0, -DZ))
# Each piece has its own collision. Empty corners of the hull stay walkable.
pieces = {
    'Torso': (-12.43, 0, 16.86, -11.45, 1.20, 17.97),
    'Head': (-11.42, 0, 16.66, -11.07, .57, 17.13),
    'Base': (-13.32, 0, 17.81, -12.52, .66, 18.36),
    'Arm A': (-11.65, 0, 16.21, -11.21, .35, 16.58),
    'Tool A': (-9.83, 0, 16.20, -9.50, .25, 16.43),
    'Arm B': (-12.17, 0, 18.04, -11.47, .39, 18.36),
    'Tool B': (-11.90, 0, 18.45, -11.53, .24, 18.91),
    'Panel A': (-11.37, 0, 17.19, -11.08, .09, 17.30),
    'Panel B': (-13.41, 0, 18.63, -12.97, .10, 19.20),
    'Panel C': (-13.13, 0, 16.96, -12.67, .11, 17.58),
}
extent = union(*pieces.values())
target = center(extent)
case = (-13.77, .85, 16.79, -13.52, 1.75, 17.49)
glass = (case[3], 1.30, center(case)[2])
foot = (SX, s.EYE, TOE)
pickup = (SX, s.EYE, 15.65)
path = [(SX, TOE), (SX, pickup[2]), (-10, pickup[2]), (-10, 3.4), (-6, 3.4)]

# Restore the north wall segment popped by the original study. The layout
# now already has the other three pieces. Never insert the old solid wall.
scene = dict(s.scene, **{'wall_x-14': s.wall})
walls = {k:v for k,v in scene.items() if k.startswith('wall_x-14')}
assert len(walls) == 4 and abs(s.wall[5]-o['door']['z0']) < 1e-6
dressing = {'dado': (s.WALL, 0, -9, -13.77, 3.2, 39),
            'board': (-13.77, .7, 3.4, -13.44, 2.5, 4.6),
            'fire': (-13.77, .9, 5.4, -13.67, 1.6, 5.8),
            'sleeve': box((-12.5,.84,19),(.44,1.2,.44)),
            'portal trim': (-13.85, H, 4.7, -13.816, H+3.5, 4.848)}
for i,(a,b) in enumerate([(-9,o['tray_recess'][0]),(o['tray_recess'][1],39)]):
    dressing[f'tray {i}'] = (s.WALL,4.55,a,s.WALL+.35,4.65,b)
# Translate flight fixtures too. Include wall arms and underslung light.
lights = {name:(-13.85, y-.06, z-.455, -13.255, y+.30, z+.455)
          for name,y,z in [('deck light',9.03,2.12),('upper light',6.75,8.12+DZ),
                           ('turn light',5.38,11.08+DZ),('lower light',3.98,14.38+DZ)]}
lights['landing light'] = box((SX,2.276, MID+1),(1.16,.088,.186))
posts = {k:shift(b,(0,0,DZ)) for k,b in s.supports.items() if k.startswith('post')}
brackets = {k:b for k,b in s.supports.items() if k.startswith('bracket')}


def optics(start):
    """Opaque slabs/webs, separate posts and narrow conservative tube boxes.
    Don't treat the game's invisible guard planes as opaque walls.
    """
    parts = {**scene, **s.shelves, **s.headers, **s.benches, **s.lifts, **brackets,
             **dressing, **lights, 'deck':s.deck, 'open leaf':s.pocket, 'lock':s.housing}
    def tube(a,b,r):
        n = max(1, round(dist(a,b)/.015)) if sum(x!=y for x,y in zip(a,b))>1 else 1
        prev = a
        for j in range(1,n+1):
            end = tuple(x+(y-x)*j/n for x,y in zip(a,b))
            parts[f'tube {len(parts)}'] = grow(hull(prev,end), r)
            prev = end

    edge = [(-13.81,1.49),(-12.4,1.49),(-10.99,1.49),(-10.99,3.225),(-10.99,4.96)]
    if start > HEAD:
        parts['return'] = s.apron
        edge += [(-11.84,4.96),(-11.84,6.26)]
    else:
        edge += [(-11.42,5.16)]  # bent out toward +Z
    edge.append((-11.89,start))
    for x,z in edge[:-1]:
        if z != 5.16:
            parts[f'post {x} {z}'] = box((x,H+.55,z),(.05,1.1,.05))
    west = -13.78 if start == HEAD else -13.61
    for h,r in ((.55,.019),(1.075,.025)):
        for (x,z),(u,v) in zip(edge,edge[1:]):
            tube((x,H+h,z),(u,H+h,v),r)
        tube((s.WALL,H+h,start),(west,H+h,start),r)
    mid = start+s.RUN
    parts['landing'] = (X0,2.32,mid,X1,H/2,mid+s.LAND)
    for z,y in [(start,H),(mid+s.LAND,H/2)]:
        for i in range(s.N):
            a,top = z+i*s.TREAD,y-i*s.RISE
            parts[f'tread {z} {i}'] = (X0,top-.4,a,X1,top,a+s.TREAD)
        for x in (-13.61,-11.89):
            # Wall rail returns to the original line at the mid landing.
            top_x = west if x < SX and y == H else x
            for j in (0,5,10,14):
                parts[f'newel {x} {z} {j}'] = box((top_x+(x-top_x)*j/14,y+.55-s.RISE*j,z+s.TREAD*j),(.05,1.1,.05))
            for h,r in ((.515,.016),(.55,.019),(1.075,.025)):
                if y==H:
                    tube((x,H/2+h,mid),(x,H/2+h,mid+s.LAND),r)
                tube((top_x,y+h,z),(x,y-H/2+h,z+s.RUN-(.039 if y<H else 0)),r)
    return parts

eyes = {'Door':s.DOOR_EYE, 'Rail':s.RAIL_EYE}
view = optics(HEAD)


def floor_zone(name):
    x,u,z,v = w['bays'][name]['bounds']
    return (x,0,z,u,0,v)


def corridor(points):
    # Continuous swept capsule boxes on axis-aligned floor legs.
    for (x,z),(u,v) in zip(points,points[1:]):
        assert x==u or z==v
        yield (min(x,u)-R,0,min(z,v)-R,max(x,u)+R,1.71,max(z,v)+R)


def staircase():
    # Bound treads, stringers and the projected tilted guard collision.
    # Its upper edge extends past the end of a flight in +Z.
    runs = {**posts, 'flat': (X0-.08,H/2-.20,MID,X1+.08,H/2+s.GUARD,LOW)}
    clear = {}
    for start,y in [(HEAD,H),(LOW,H/2)]:
        for i in range(s.N):
            z,t = start+i*s.TREAD,y-i*s.RISE
            key = f'{start}/{i}'
            runs[key] = (X0-.08,max(0,t-.40),z,X1+.08,t+1.34,z+s.TREAD+.62)
            clear[key] = (X0,t,z,X1,t,z+s.TREAD)
    clear['flat'] = (X0,H/2,MID,X1,H/2,LOW)
    clear['toe'] = (X0,0,TOE,X1,0,END)
    return runs,clear


runs,surfaces = staircase()
deck = {'deck':s.deck, 'bow':(-11.93,H,4.92,-10.95,H+s.GUARD,5.20),
        'wall rail':(-13.81,3.03,HEAD-.03,-13.58,H+s.GUARD,MID+.03),
        **{f'guard {i}':(x,H,z,u,H+s.GUARD,v)
           for i,(x,u,z,v) in enumerate(o['balcony']['guards'][:2])}}
build = {**runs, **deck, **lights, **brackets, 'runout':pad}
stock = floor_zone('structural_stock')
solids = {v['id']:scene[v['id']] for v in w['solids'] if v['solid'] and v['id'] in scene}
col = {k:b for k,b in scene.items() if k.endswith('_-12.5_19')}
col['sleeve'] = dressing['sleeve']
hall = {**s.shelves, **s.headers, **s.benches, **s.bench_work}
spawn = box(add(s.SPAWN,(0,.855,0)), (s.BODY,1.71,s.BODY))
fixed = {**solids, **dressing, **s.fixtures, **hall, **s.lifts, **s.ropes}
fixed_groups = {
    f'Layout except floor ({len(scene)})': scene,
    f'Collision subset ({len(solids)})': solids,
    'Runout, full width': {'pad':pad},
    'Stair, posts and deck': {**runs,**deck,**lights,**brackets},
    'Walkway to Y 2.10': {'lane':s.walk},
    'Foot Bay floor': {'foot':s.bay},
    'Both rigs and stores': {**s.fixtures, **s.stores},
    'Structural stock floor': {'stock':stock},
    'Z 19 column, sleeve and base': col,
    'Remaining bays': {k:floor_zone(k) for k in w['bays'] if k not in ('foot','structural_stock')},
    'Hall shelving, headers and benches': hall,
    'Ropes ±1.50': s.ropes,
    'Lift shafts': s.lifts,
    'Access decks and hardware': {k:b for k,b in scene.items() if any(t in k for t in
                                   ('8.4','20.6','rear_inner','rear_outer'))},
    'Spawn': {'spawn':spawn},
}
groups = {'Wreck':pieces, 'Case':{'case':case}, 'Structure': build}


def moves(key):
    route = s.routes[key]
    yield from s.sweep(key)
    for stop in ('boarding','get_off'):
        d = route[stop]
        a,b = d['step'],d['deck']
        yield 'access','gate walk',next(corridor([(a[0],a[2]),(b[0],b[2])]))
    if 'upend_capture' in route:
        cap = route['upend_capture']
        x,_,z = cap['mast_at_bar']
        yield 'capture','upend',grow((x,cap['y'][0],z,x,cap['y'][1],z),10+cap['radius'])
    if key in s.layout['crane']['ride']['routes']:
        live = s.layout['crane']['ride']['routes'][key]
        # Enclose both hip alignment windows including the live deck, load
        # and rig together. High enough to include the upper cable.
        for phase in ('pickup_capture','landing_capture'):
            x,y,z = route[phase]['mast_at_bar']
            r = live[phase]['radius']+5
            yield 'capture','live hip window',(x-r,0,z-r,x+r,25,z+r)


def sweeps():
    # Cache minima for each task, element and phase. Broad boxes prune
    # comparisons only when their lower bound cannot improve any minimum.
    results = {}
    c = w['crane']
    bridge = (c['runways'][0]-.5,min(s.bridge[1],scene['crane_trolley'][1]),c['runway_span'][0]-.5,
              c['runways'][1]+.5,25,c['runway_span'][1]+.5)
    for group,parts in groups.items():
        lo = union(*parts.values())
        best = results[group] = {}
        def record(b, task, phase, kind):
            tags = (task, phase, kind, 'all')
            padded = grow(b,s.MARGIN)
            bound = gap(padded,lo)
            if all(t in best and bound>=best[t][0] for t in tags):
                return
            d,k,_ = nearest(parts, {kind:padded})
            item = (d,task,phase,kind,k,gap(parts[k],b))
            for t in tags:
                if t not in best or d < best[t][0]:
                    best[t] = item
        record(bridge,'overhead','bridge','trolley')
        for key,boxes in motion.items():
            for phase,kind,b in boxes:
                record(b,key,phase,kind)
    return results


motion = {key:list(moves(key)) for key in s.tasks}


def overhead(obstacles):
    return min((b[1]-p[4],k,i) for i,p in surfaces.items() for k,b in obstacles.items()
               if b[4]>p[4] and b[0]<=p[3] and b[3]>=p[0] and b[2]<=p[5] and b[5]>=p[2])


def tops(e):
    return [k for k,b in pieces.items() if not blocker(e,(center(b)[0],b[4],center(b)[2]),
            {**view, **{j:v for j,v in pieces.items() if j!=k}})]


def walk_gap(points,boxes):
    return nearest(dict(enumerate(corridor(points))),boxes)



def check():
    assert len(s.tasks)==31 and s.MARGIN==.15 and len(w['zones'])==7
    assert all(gap(a,b)>0 for i,a in pieces.items() for j,b in pieces.items() if i!=j)
    assert s.PITCH<45 and min(overhead(lights)[0],overhead(scene)[0],14.7-H)>2.1
    assert nearest(runs,dressing)[0]>0 and nearest(build,{k:b for k,b in scene.items() if k not in walls})[0]>0
    assert gap(old_pad,pieces['Torso'])==0 and gap(old_pad,case)==0
    for k,boxes in fixed_groups.items():
        assert nearest(pieces,boxes)[0]>.15 and nearest(groups['Case'],boxes)[0]>0,k
    assert nearest(pieces,groups['Case'])[0]>.15
    assert all(not blocker(e,target,view) and {'Torso','Head','Arm A'}<=set(tops(e)) for e in eyes.values())
    for e in eyes.values():
        assert blocker(e,target,view|pieces)=='Torso'
    for e in (pickup,foot):
        assert not blocker(e,glass,view|pieces)
        assert all(not blocker(e,(glass[0],y,z),view|pieces) for y in case[1::3] for z in case[2::3])
    assert dist(pickup,glass)<s.REACH<dist(foot,glass)
    assert blocker((-16,6.67,5.4),target,view)=='wall_x-14_south'
    assert not blocker((-11.33,6.67,1.88),s.targets['Workbench 1'],view|pieces)
    old = optics(s.HEAD)
    for name,p in s.targets.items():
        assert bool(blocker(s.RAIL_EYE,p,view|pieces)) == bool(blocker(s.RAIL_EYE,p,old))
    steps = fixed|pieces|posts|{'case':case}
    assert walk_gap(path,steps)[0]>.15
    assert walk_gap([(-10.5,pickup[2]),(-10.5,17.5)],steps)[0]>.15
    result = sweeps()
    for name,values in result.items():
        assert all(values[key][0]>0 for key in s.tasks),name
        assert values['all'][0]>0
    return result


def report(result):
    wreck = result['Wreck']
    def distances(tag):
        return ' | '.join(f'{r[tag][0]:.3f}' for r in result.values())

    def row(tag,label):
        d,key,phase,kind,part,raw = wreck[tag]
        return f'| {label} | {distances(tag)} | {key} / {part} |'

    parts = '\n'.join(f'| {k} | {b[0]:.2f}…{b[3]:.2f} | {b[2]:.2f}…{b[5]:.2f} | {b[4]:.2f} |'
                      for k,b in pieces.items())
    static = []
    for k,v in fixed_groups.items():
        ds = [nearest(g,v)[0] for g in (pieces,groups['Case'])]
        if k.startswith(('Layout','Collision')):
            v = {i:b for i,b in v.items() if i not in walls}
        extra = '—' if k.startswith(('Runout','Stair')) else f'{nearest(build,v)[0]:.3f}'
        static.append(f'| {k} | {ds[0]:.3f} | {ds[1]:.3f} | {extra} |')
    moving = [row(k,label) for k,label in [
        ('route','Aligned, lift and carry'),('empty','Empty stops and transfer'),
        ('capture','Capture windows'),('access','Board and exit steps'),
        ('hook','Hook'),('mast cable','Mast cable'),('spreader','Spreader'),('stowed','Stowed gear'),
        ('lines','Lower lines'),('load','Load'),('hanger','Hanger'),('rider','Rider and deck'),
        ('arm system','Rotating arms'),('upend','Arm upend capture'),
        ('live hip window','Live hip windows'),('bridge','Bridge and trolley')]]
    tasks = [f"| {r['index']} | `{k}` | {distances(k)} | {wreck[k][2]} / {wreck[k][3]} |"
             for k,r in sorted(s.routes.items(),key=lambda pair: pair[1]['index'])]
    rays = []
    for label,e in [*eyes.items(),('Toe',foot),('Pickup',pickup)]:
        p = target if label in eyes else glass
        yaw,down = angles(e,p)
        rays.append(f'| {label} | {fmt(e)} | {yaw:.1f}° | {down:.1f}° | {dist(e,p):.2f} | Pass |')
    fov = degrees(atan(16/9*tan(radians(75/2))))
    at = angles(s.DOOR_EYE,target)[0]
    walk = fixed|pieces|posts|{'case':case}
    corners = max(dist(pickup,(glass[0],y,z)) for y in case[1::3] for z in case[2::3])
    book = (glass[0]-.08,glass[1],glass[2])
    east = max(b[3] for b in pieces.values())
    gap_z = stock[2]-s.bay[5]
    def span(e):
        bearings = [angles(e,(x,0,z))[0] for b in pieces.values()
                    for x in b[::3] for z in b[2::3]]
        return max(bearings)-min(bearings)
    def face_angle(e):
        return abs(angles(e,(*glass[:2],case[2]))[0]-angles(e,(*glass[:2],case[5]))[0])
    def rim(e):
        # Where the line to the book crosses the plane of the glass.
        return .35-abs(glass[2]-e[2])*(glass[0]-book[0])/(e[0]-book[0])
    assert min(rim(foot),rim(pickup))>.05
    join = '\n'.join
    return f"""# Builder wreck and backup manual · placement study

**Move the straight stair {abs(DZ):.2f} m north.** Start at the south edge of the main deck. Put the fallen torso just beyond the new runout and the red case on the west wall. The player walks toward the book, then turns left past the broken arm into Foot Bay. Keep the wreck solid, static and untargetable.

**Pass for fit, pickup and both aimed sightlines. Fail for an automatic opening reveal.** The player must turn south. A fall down the flights fits the scene. A vertical drop from the balcony does not.

[Plan and section](placement-study.svg) · [Parent study](../spatial-study.md) · [Built geometry](../../../../models/orientation-room/README.md) · [Crane study](../../crane-hook-ride/spatial-study.md) · [Regenerate](placement_study.py) with `python3 design/game/orientation-room/intro/placement_study.py`. World metres, X east, Y up, Z south. Pairs are X,Z. Study only.

## Why move the stair

**Fail · existing toe {s.TOE:.2f}, runout through {old_pad[5]:.2f}.** There is {gap_z:.2f} between Foot Bay and structural stock, {gap_z-2*s.MARGIN:.2f} with 0.15 on both edges. West of Foot Bay the lined wall leaves {s.bay[0]+13.77:.2f} across, already occupied by the stair. West of stock it leaves {stock[0]+13.77:.2f}, interrupted by the Z 19 base. Even turning a solid 4 × 3 box leaves at least 3 m on its short axis. In the cross aisle the fork boarding deck starts at Z 16.75. A full rectangle fails even with the revised stair.

For the individual scatter below the old pad intersects **{', '.join(k for k,b in pieces.items() if gap(old_pad,b)==0)}** and the case. The torso overlaps it by {X1-pieces['Torso'][0]:.2f} across and {old_pad[5]-pieces['Torso'][2]:.2f} along Z. To leave 0.15 at its front the old end must retreat at least {old_pad[5]-pieces['Torso'][2]+.15:.2f}. The case needs {old_pad[5]-case[2]+.15:.2f} of retreat at the same margin. Removing the 1.30 return is the smallest simple change tested that preserves both flights and flats as units. No bay, spawn, column or crane stop moves.

## Stair and fall

- **Pass · pitch.** Keep X {X0}…{X1}, {X1-X0-2*st['rail']:.2f} clear inside the rails. Keep 14 × {s.RISE:.2f} rise / {s.TREAD:.2f} going twice. Flush hidden ramps descend +Z from (Z,Y) ({HEAD:.2f}, {H}) to ({MID:.2f}, 2.52) and ({LOW:.2f}, 2.52) to ({TOE:.2f}, 0). Pitch {s.PITCH:.2f}°, {45-s.PITCH:.2f}° below 45°. Keep the 2.00 landing and 2.00 runout through Z {END:.2f}. The 0.52 body has {X1-X0-.16-s.BODY:.2f} spare across. Keep the underside closed.
- **Pass · overhead.** Move landing posts to Z {MID+.12:.2f} and {LOW-.12:.2f}. Translate the three flight/turn fittings and under-landing light with the stair. Remove the table, book and table light above. Least clearance over high tread edges is {overhead(scene)[0]:.2f} to layout steel, {14.7-H:.2f} to the duct and **{overhead(lights)[0]:.2f}** to the lower fitting against 2.10 required. Keep the existing tray recess. The flight guard envelopes leave {nearest(runs,dressing)[0]:.2f} to the dado. The original north deck guard still clears the Z 1 column by {gap(deck['guard 0'],scene['crane_column_-12.5_1']):.2f}.
- **Continuous guard.** Run both south tubes from (−10.99, 4.96) via (−11.42, 5.16) to the stair post (−11.89, 5.00). Bow them outward 0.20 with a scuff on the inside. Keep the 0.55 midrail, 1.10 top and continuous collision across the chord and into the flight guard. Keep the stair mouth open. Use a wall bracket in place of the first west post foot. Wall-mount the west handrail at X −13.78 at the head, tapering to −13.61 at the landing. Keeping the first post and tube at −13.61 clips the door ray.
- **Fail · direct drop.** The kink is {hypot(target[0]+11.42,target[2]-5.16):.2f} horizontally from the wreck centre for a {H:.2f} descent. No balcony edge sits vertically above usable debris space here. Suggest a glancing impact at the stair mouth, a tumble down the two flights and a skid {target[2]-TOE:.2f} past the toe. Align scrape marks with +Z and let the detached tool travel east. The rail stays intact. The fall has no dynamics simulation.

## Floor placement

**Pass · separate solids.** The overall scatter spans {extent[3]-extent[0]:.2f} × {extent[5]-extent[2]:.2f}, centred at ({fmt(target)}). Keep every mesh and its collision inside its own box, bottom Y 0. Empty corners and the opening between Arm A and Tool A matter. A single hull would block stock, the column and boarding.

| Piece | X | Z | Top Y |
|---|---|---|---:|
{parts}

**Pass · backup case.** Mount on the 0.08 lining, facing +X. Centre ({center(case)[0]:.3f}, {fmt(center(case)[1:])}), width along Z 0.70, depth 0.25, height 0.90. Front at ({fmt(glass)}), {nearest(pieces,groups['Case'])[0]:.3f} minimum from debris. Stand the 0.35 × 0.45 book upright with 0.12 depth, centre ({fmt(book)}), just behind flush glass. Keep the red rim shallow for the oblique approach. Put the pickup point on the pane. Leave no intervening opaque collider.

**Pass · walk.** From the toe follow {' → '.join('('+fmt(p)+')' for p in path)}. Stop at the second point to take the book, then head east and north. The swept 0.52 × 1.71 player box has {walk_gap(path,walk)[0]:.3f} minimum spare against fixed obstacles, debris and case, excluding supporting surfaces and floor paint. The approach starts on the centreline between the rail ends. From Z 15.65 branch down X −10.50 to the fork step at Z 17.50 with {walk_gap([(-10.5,pickup[2]),(-10.5,17.5)],walk)[0]:.3f} spare. Use the east side to pass the wreck. The wall side ends at the debris.

## What the player sees

Angles from east toward south, depression positive. Door and rail aim at the scatter centre inside the torso. Toe and pickup aim at the glass centre. First hits exclude the target itself.

| Eye | X,Y,Z | Yaw | Down | Distance | Ray |
|---|---|---:|---:|---:|---|
{join(rays)}

**Fail · first frame facing east.** At the fully raised leaf (4.0 s, bottom Y 8.54), a level 75° vertical view at 16∶9 covers ±{fov:.1f}° horizontally. The doorway bearing misses by {at-fov:.1f}°. Even the nearest angular corner of the scatter is at {angles(s.DOOR_EYE,(east,0,extent[2]))[0]:.1f}°. From the earlier lever stance (−16, 6.67, 5.40) the south wall blocks the ray outright. Door timing does not fix that. A player already looking down the stair from the threshold can see it. Keep free look and treat the turn as part of discovery, or revisit the room axis if the first frame is essential.

**Pass · after turning.** At the door the unobstructed top-centre samples are {', '.join(tops(s.DOOR_EYE))}. At the rail they are {', '.join(tops(s.RAIL_EYE))}. Include other debris as occluders for these samples. The centre ray enters the torso first from both eyes. Before occlusion the scattered pieces span only {span(s.DOOR_EYE):.1f}° from the door and {span(s.RAIL_EYE):.1f}° from the rail. Turn the pale chest and the detached sensor up toward the viewer. The [concept views](README.md) frame them much larger.\n\nThe built north tube at Z 1.49 clips the Workbench 1 centre in both old and revised rail checks (the earlier schematic used 1.45). Z 1.88 clears that bench. No new losses among the eleven original targets.

**Fail · immediate pickup.** The case is {dist(foot,glass)-s.REACH:.2f} beyond {s.REACH:.2f} at the toe, visible {angles(foot,glass)[0]-90:.1f}° right of the descent. **Pass** after {pickup[2]-TOE:.2f} on the flat. With eye Y {s.EYE}, the book centre is {dist(pickup,book):.2f} away, the farthest glass corner {corners:.2f}. All four corner rays clear at both stations. The face spans {face_angle(foot):.1f}° at the toe and {face_angle(pickup):.1f}° at pickup. The ray to the book centre passes {rim(foot):.3f} inside the near edge of the glass at the toe and {rim(pickup):.3f} at pickup. Keep the flush rim within 0.05 so the book centre reads even at that angle.

## Minimum gaps

**Pass · fixed.** Shortest 3D box separations. Structure includes revised stair, runout, balcony, supports and fittings. Exclude supporting floor, intentional structure-to-west-wall contacts and the case back against its lining. The shell behind the lining is included for the case. Floor reserves use Y 0. The seven layout zone IDs carry no bounds. Their equipment is checked through world-transformed solids and route envelopes.

| Existing geometry | Wreck | Case | Structure |
|---|---:|---:|---:|
{join(static)}

**Pass · all {len(tasks)} routes.** Values below already include **0.15 per moving face**. Closest rig is the empty fork rider against Tool A, {wreck['empty'][5]:.3f} raw / {wreck['empty'][0]:.3f} padded. The extra pedestrian check at its gate gives {wreck['access'][5]:.3f} / {wreck['access'][0]:.3f}. Closest load is the left shin against the torso, {wreck['load'][5]:.3f} / {wreck['load'][0]:.3f}. Columns give independent minima. The last column identifies the wreck pair only.

| Sweep | Wreck | Case | Structure | Route / piece |
|---|---:|---:|---:|---|
{join(moving)}

### Per route · padded minima

| # | Task | Wreck | Case | Structure | Limiting wreck phase / element |
|---:|---|---:|---:|---:|---|
{join(tasks)}

### Scope

Use [study.py](../study.py) for layout transforms, both rig positions, rope drops, shafts and continuous waypoint sweeps with mast offsets, cable contacts, spreaders, endpoint load bounds, rider, hanger, empty stops, high lane and clipped capture rectangles. Include the 10 m arm rotation bounds, both upend windows, live hip offsets and windows, bridge/trolley travel and standing corridors through the gates. Check the current four west wall segments, portal trim, deck, opaque treads, individual guard tubes and posts from [build.py](../../../../models/orientation-room/build.py). The optical test uses short enclosing boxes along slopes. Invisible collision planes are excluded from rays.

These are design bounds in rest poses with separate motion checks. Arbitrary steering, mobile equipment left in the path, dynamic occlusion, lighting and player recognition remain untested. No Godot, rendered review or playtest.
"""


def drawing():
    ink,grey,teal,blue,amber,red = '#162e39','#496170','#00766b','#3759a8','#ad540e','#bb3344'
    light,mint,sand,white = '#e7eff3','#d2efe8','#ffe0aa','#ffffff'
    out = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1500 1540" width="1500" height="1540">',
           '<title>Builder wreck, west stair and manual case</title>',
           '<desc>Two scaled plans and a projected stair profile. Walk south to the case, then east around the wreck.</desc>',
           '<style>text{font-family:Arial,Helvetica,sans-serif}path{stroke-linejoin:round;stroke-linecap:round}</style>']
    emit = out.append
    def rect(x,y,w,h,c,b='none',sw=1,dash='none'):
        emit(f'<rect x="{x:.2f}" y="{y:.2f}" width="{w:.2f}" height="{h:.2f}" fill="{c}" stroke="{b}" stroke-width="{sw}" stroke-dasharray="{dash}"/>')
    def line(points,color,width=2,dash='none'):
        d = ' L'.join(f'{x:.2f},{y:.2f}' for x,y in points)
        emit(f'<path d="M{d}" fill="none" stroke="{color}" stroke-width="{width}" stroke-dasharray="{dash}"/>')
    def dot(p,c,r=5):
        emit(f'<circle cx="{p[0]:.2f}" cy="{p[1]:.2f}" r="{r}" fill="{c}" stroke="white" stroke-width="2"/>')
    def label(x,y,t,n=17,c=ink,a='start',weight=400):
        emit(f'<text x="{x:.1f}" y="{y:.1f}" font-size="{n}" font-weight="{weight}" text-anchor="{a}" fill="{c}">{escape(t)}</text>')
    rect(0,0,1500,1540,'#f7f9f8')
    rect(0,0,1500,108,ink)
    label(50,47,'Builder wreck  /  Backup manual',33,white,weight=700)
    label(51,82,'West wall     •     1.30 m stair shift north     •     Turn south for the reveal',19,mint)
    label(1450,47,'ORIENTATION     /     02',17,mint,'end',700)
    label(1450,82,'Study only     ·     metres     ·     +X right     +Z down',17,white,'end')
    label(50,151,'01    Door to hangar',23,ink,weight=700)
    label(594,151,'02    At the foot of the stair',23,ink,weight=700)
    for close in (False,True):
        x0,z0,x1,z1,ox,scale = (-14.3,14,-8.3,19.8,595,140) if close else (-15,0,-4,20.3,56,40)
        def xy(x,z):
            return ox+(x-x0)*scale,192+(z-z0)*scale
        def block(b,*args):
            x,z,u,v = max(x0,b[0]),max(z0,b[2]),min(x1,b[3]),min(z1,b[5])
            if u>x and v>z:
                rect(*xy(x,z),(u-x)*scale,(v-z)*scale,*args)
        def draw(ps,*args):
            line([xy(*p) for p in ps],*args)
        def note(x,z,t,n=16,c=ink,weight=400):
            a,b=xy(x,z)
            label(a,b+5,t,n,c,'middle',weight)
        block((x0,0,z0,x1,0,z1),white)
        block(s.walk,'#edf7ef')
        block(s.bay,light,'#99b1bf')
        block(stock,'#f4ebdd','#c9ac7c')
        for b in s.fixtures.values():
            block(b,'#cedce2','#99b1bf')
        for x in range(int(x0),int(x1)+1):
            draw([(x,z0),(x,z1)],'#c8d4d8',1,'2 6')
            if close or x%2==0:
                label(xy(x,z0)[0],181,str(x),14,grey,'middle')
        for z in range(int(z0),int(z1)+1,1 if close else 2):
            draw([(x0,z),(x1,z)],'#c8d4d8',1,'2 6')
            label(ox-10,xy(x0,z)[1]+5,str(z),14,grey,'end')
        for b in walls.values():
            block(b,grey)
        for k,b in scene.items():
            if k.startswith('crane_base_-12.5'):
                block(b,'#82939c',ink)
        block(s.deck,mint,teal,2)
        for z in (HEAD,LOW):
            for i in range(s.N):
                a = z+i*s.TREAD
                block((X0,0,a,X1,0,a+s.TREAD),'#d7e9e8','#87aaa9')
        block((X0,0,MID,X1,0,LOW),white,teal)
        block(pad,mint,teal,1.8)
        if close:
            block(old_pad,'none',red,2,'8 6')
            block(dressing['dado'],ink)
            # Floor projection of the empty rider's vertical stop.
            b = next(b for p,k,b in motion['fork'] if p=='empty' and k=='rider' and b[1]<.1)
            block(grow(b,s.MARGIN),'#e3e6fa',blue,1.8,'5 5')
            block(b,'#c5cef2',blue,2)
            draw([(-10.50,15.65),(-10.50,17.5),(-9.75,17.5)],blue,3,'6 6')
            dot(xy(-10.50,17.5),blue,6)
            draw([(SX,TOE),(glass[0],glass[2])],red,2,'4 6')
            draw([(SX,pickup[2]),(glass[0],glass[2])],red,3)
            draw(path[:3]+[(-10,14.34)],teal,5)
            draw([(-10.07,14.46),(-10,14.34),(-9.93,14.46)],teal,5)
            for p in path[:2]:
                dot(xy(*p),teal,8)
        else:
            draw(path,teal,4)
            draw([(-6.25,3.25),(-6,3.4),(-6.25,3.55)],teal,4)
            draw([(-10.99,4.96),(-11.42,5.16),(-11.89,5)],amber,5)
            for e in eyes.values():
                draw([(e[0],e[2]),(target[0],target[2])],blue,1.7,'5 4')
                dot(xy(e[0],e[2]),blue,6)
        for k,b in pieces.items():
            block(b,sand,amber,1.8 if close else 1)
        block(case,red)
        dot(xy(target[0],target[2]),amber,6 if close else 4)
        if close:
            for k,t in zip(pieces,['Torso','H','Base','A','T','B','T','','','']):
                b=pieces[k]
                if t:
                    note(center(b)[0],center(b)[2],t,16,ink,700)
            note(-13.645,17.14,'M',17,white,700)
            note(-12.5,19,'Z 19',16,white,700)
            note(-12.75,14.31,'Toe  14.56',16,ink,700)
            note(-12.75,15.08,'2.00 runout',17,teal,700)
            note(-12.66,16.16,'Pickup  15.65',16,teal,700)
            note(-11.34,14.73,'Foot Bay',18,grey,700)
            note(-9.35,14.72,'To spawn',16,teal,700)
            note(-9.67,15.99,'Tool A',14,amber,700)
            note(-10.5,16.66,'Fork step',15,blue,700)
            note(-9.04,17.35,'Rider deck',17,blue,700)
            note(-9.04,17.62,'+ 0.15 margin',15,blue)
            note(-9.75,19.09,'Structural stock',18,grey,700)
            note(-9.75,19.38,'Z 17.50 onward',16,grey)
            note(-12.76,19.55,'Column base',15,grey)
            note(-12.83,17.71,'Old end  17.86',14,red,700)
        else:
            note(-12.87,2.23,'Deck',15,teal,700)
            note(-14.46,2.8,'Door',14,blue,700)
            note(-10.35,1.85,'Rail',15,blue,700)
            note(-7.5,2.35,'Walkway',17,grey)
            note(-6,4.05,'Spawn',16,teal,700)
            note(-6.07,7.2,'Foot Bay',18,grey,700)
            note(-6.07,7.85,'Rig envelopes',15,grey)
            note(-12.76,9.76,'Flat',15,ink)
            note(-6.9,18.86,'Structural stock',16,grey,700)
            note(-6.9,19.51,'Z 17.50–23.50',15,grey)
            block((-14.3,0,14,-8.3,0,19.8),'none',ink,2,'8 6')
            note(-7.8,14.42,'02',16,ink,700)
        rect(*xy(x0,z0),(x1-x0)*scale,(z1-z0)*scale,'none','#95a7ad')
    label(56,1040,'Blue dashed lines show the two sightlines.',16,blue)
    label(56,1066,'Green follows the walk to the hangar spawn.',16,teal)
    label(595,1040,'M   Manual case       H   Head       A / B   Arms       T   Tools       Blank amber boxes   Panels',17,ink,weight=700)
    label(595,1066,'Red dashes trace the former runout. Leave the blue approach to the fork deck open.',17,grey)
    line([(50,1098),(1450,1098)],'#bbcbcf',1)
    label(50,1140,'03    Descent along +Z',23,ink,weight=700)
    label(1450,1140,'Vertical projection   /   X offsets omitted   /   equal scales',16,grey,'end')
    # Same scale vertically and horizontally for the section.
    def side(z,y):
        return 270+z*40,1455-y*40
    def profile(points,*args):
        line([side(*p) for p in points],*args)
    profile([(0,0),(20.3,0)],ink,2)
    levels = [(1.45,H),(HEAD,H),(MID,H/2),(LOW,H/2),(TOE,0)]
    profile(levels,teal,7)
    profile([(TOE,0),(END,0)],teal,7)
    for h in (.55,1.10):
        profile([(z,y+h) for z,y in levels[1:]],amber,2.5)
    for z,y in levels[1:]:
        profile([(z,y),(z,y+1.10)],amber,2)
    for b,c in [(case,red),*[(v,amber) for v in pieces.values()]]:
        rect(*side(b[2],b[4]),40*(b[5]-b[2]),40*(b[4]-b[1]),c)
    for e in eyes.values():
        profile([(e[2],e[1]),(target[2],target[1])],blue,1.7,'6 5')
        dot(side(e[2],e[1]),blue)
    profile([(TOE,s.EYE),(glass[2],glass[1])],red,2.5)
    dot(side(TOE,s.EYE),red)
    for z in (HEAD,MID,LOW,TOE,END,19):
        x,y=side(z,0)
        line([(x,y+5),(x,y+13)],grey,1)
        label(x,y+34,f'{z:.2f}',15,grey,'middle')
    label(245,1194,'Elevated eyes',16,blue,'end')
    label(245,1258,'Y 5.04',16,teal,'end')
    label(245,1460,'Y 0',16,ink,'end')
    label(564,1206,'Continuous guard',16,amber,weight=700)
    line([(554,1202),(502,1202),(471,1209)],amber,1.5)
    label(644,1388,'2.00 landing',15,teal,'middle')
    label(1160,1240,'33.69° pitch',21,teal,weight=700)
    label(1160,1272,'2.48 m least headroom',17,grey)
    label(1160,1342,'1.71 m to glass',21,red,weight=700)
    label(1160,1374,'From the turn at Z 15.65',17,grey)
    label(1160,1440,'1.20 m high torso',18,amber,weight=700)
    emit('</svg>')
    return '\n'.join(out)+'\n'


if __name__ == '__main__':
    md,svg = report(check()),drawing()
    (HERE/'placement-study.md').write_text(md,encoding='utf-8')
    (HERE/'placement-study.svg').write_text(svg,encoding='utf-8')

