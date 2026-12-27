#!/usr/bin/env python3
"""Open shoulder. Coordinates of the painted profile in the helpers below are
robot X,Y,Z at 18.5 degrees out. All parts, seats and paths use e,f,-t."""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit
import motor
from motor import X, Y, Z, O, neg
from kit import Page, Sub, rod, box, bar, prism

P = motor.Kitbag()
add = P.add
C = (2.45, 0, 14.40)
R = kit.turned(O, Y, 18.5)[0]
I = tuple(zip(*R))
T = R, kit._mv(R, neg(C))
v = lambda x,y,z: kit._mv(R, (x,y,z))
point = lambda x,y,z: v(x-C[0],y,z-C[2])
world = lambda q: tuple(a+b for a,b in zip(C,kit._mv(I,q)))
convert = lambda shape: kit._put(shape,T)
def plate(points,a,b):
    return convert(prism(points,'y',a,b))
def block(x0,x1,y0,y1,z0,z1):
    return convert(box(x0,x1,y0,y1,z0,z1))
def beam(a,b,w,lo,hi):
    y = (hi+lo)/2
    return convert(bar((a[0],y,a[1]),(b[0],y,b[1]),w,hi-lo,up=Y))

# Screw lanes are checked in assembly order. A long straight extension
# reaches the four ear threads through the space between the two legs.
drivers = []
def bolts(tag,page,pts,d,size,n,job,hosts,apart,reach=.34,sunk=False):
    first = len(P)
    P.screws(tag,page,pts,d,size,n,job,hosts,sunk=sunk,apart=apart)
    for screw in P[first:]:
        for q in screw.placed:
            # First rod is the head, second is the shank.
            head = screw.add[0]
            a = q.put(tuple((x+y)/2 for x,y in zip(head.lo,head.hi)))
            axis = kit._unit(tuple(b-a0 for a0,b in zip(a,q.put(
                tuple((x+y)/2 for x,y in zip(screw.add[1].lo,screw.add[1].hi))))))
            nose = tuple(x-(size*.0005+.0001)*z for x,z in zip(a,axis))
            drivers.append((screw,screw.pn,kit._Wall(rod(nose,neg(axis),reach,(size*.00065 if sunk else size*.00112)),'driver')))

def sides(tag,page,sites,y,size,n,job,hosts,apart,**kw):
    for s, end in ((1,'f'),(-1,'b')):
        bolts(tag+end,page,[point(x,s*y,z) for x,z in sites],(0,-s,0),size,n,
              job,hosts,(0,s*apart,0),**kw)

def armour(no,name,page,solids,job,joint,hold,way,apart,mat='frame',
           made='aluminium forging',both=False,**kw):
    return add('AR-'+str(no),name,page,solids,job,joint,hold,way=[way],apart=apart,
               carry='crane',tool='hoist',mat=mat,made=made,mirror='y' if both else '',**kw)

# Rolled neck. The open underside straddles the socket, with no ring across
# the three moving motors. The two deep cheeks are continuous bent sections.
def polar(r,a):
    return r*math.cos(math.radians(a)),14.4+r*math.sin(math.radians(a))

def sector(x0,x1,start,end,ri,ro,n):
    # Signed depth follows the rolled section exactly. The 7.5 degree
    # stations are drawing chords only.
    def profile(y,z):
        u,w = math.radians(start),math.radians(end)
        r = math.hypot(y,z)
        limits = (z*math.cos(u)-y*math.sin(u), y*math.sin(w)-z*math.cos(w))
        return min(r-ri,ro-r,(max if end-start>180 else min)(limits))
    def depth(p):
        x,y,z = world(p)
        return min(x-x0,x1-x,profile(y,z-14.4))
    facets = [convert(prism([polar(r,a+(end-start)*j/n)
                             for r,j in ((ri,0),(ro,0),(ro,1),(ri,1))],
                            'x',x0,x1)) for a in
              [start+(end-start)*k/n for k in range(n)]]
    return [kit._hull([p for f in facets for face in f.faces for p in face],
                     depth,[face for f in facets for face in f.faces])]

inside = armour(671,'Inner hoop','hoop',sector(1.95,1.98,-15,195,.883,1.020,28),
    'keeps the inboard seam round as the arm turns','two screws in each stave',
    'armour stand jaws on the ends',v(-.4,0,0),v(-.86,0,0),'dark','rolled steel')
# Build the crown stave once, then rotate to all seven stations around robot X.
staves = armour(672,'Drum stave','staves',
    sector(1.98,2.59,75.1,104.9,.940,.963,4)
    +sum((sector(x,x+.045,75.1,104.9,.895,.942,4) for x in (1.98,2.545)),[]),
    'keeps grit off the turning joint','a pair of screws through each hoop',
    'stand fingers on the end bosses',v(.72,0,0),v(-.34,0,.36),'steel',
    'formed aluminium',around=(7,O,v(1,0,0),30))
# Seven stations extend from -90 to +90 relative to the crown.
staves.placed = [kit.Placed(staves,O,kit.turned(O,v(1,0,0),a)[0])
                 for a in (0,-30,30,-60,60,-90,90)]
outside = armour(673,'Outer hoop','outer',sector(2.59,2.62,-15,195,.883,1.020,28),
    'carries the drum on the frame','four screws through the crosshead',
    'stand jaws on the rim',v(.36,0,0),v(.04,0,.19),'frame','rolled steel')
angles = [a+h for a in range(0,181,30) for h in (-9,9)]
for side,x,k,hoop in ((-1,1.963,'inner',inside),(1,2.607,'outer',outside)):
    bolts(k,k+'bolts',[point(x,*polar(.924,a)) for a in angles],
          v(-side,0,0),12,.050,'hold the stave end against the hoop',
          [hoop,staves],v(side*.6,0,0),sunk=True)
cross = armour(674,'Drum crosshead','cross',
    [block(2.62,2.66,-.51,.51,15.072,15.221)]
    +[block(2.66,2.826,y,y+.10,15.095,15.216) for y in (-.26,.16)]
    +[block(2.66,2.90,y,y+.10,15.072,15.140) for y in (-.51,.41)],
    'ties the hoop above the shoulder to both side frames',
    'four cap screws into the outer hoop','stand fingers hold the crosshead level',
    v(.6,0,0),v(.22,0,.34),'frame')
bolts('drum','crosslock',[point(2.66,s*y,15.19) for s in (-1,1) for y in (.44,.49)],
      v(-1,0,0),16,.065,'fasten the crosshead to the hoop',[cross,outside],v(.48,0,.36))

# Two separate feet face the M24 sleeves. A deeper land outside the washer
# circle accepts the side screws without entering a driver lane.
feet = armour(675,'Ear foot','feet',
    [box(.30,.34,.318,.51,-1.21,-.75),box(.34,.402,.418,.51,-1.21,-.75)],
    'brings each truss back to the two threads in one ear',
    'four truss screws and two M24 shoulder screws','stand locators through both M24 holes',
    (.40,0,0),(.03,.12,-.4),'frame','forged steel',True)
# The triangular web is open between its three chords. The straight lower
# shoe is in arm axes. All other chords follow the level profile.
base = [world((.365,0,-h)) for h in (.8,1.16)]
upper,lower = [(p[0],p[2]) for p in base]
peak = (2.81,15.11)
elbow = (3.84,14.31)
rail = armour(676,'Side truss','truss',
    [box(.30,.405,.51,.55,-1.21,-.75),
     beam(upper,peak,.102,.51,.55),beam(peak,elbow,.112,.51,.55),
     beam(elbow,lower,.125,.51,.55),beam(upper,elbow,.095,.51,.55),
     block(2.69,2.91,.51,.55,15.04,15.177),
     block(3.73,3.98,.51,.55,14.245,14.49)],
    'takes the nose load back to the foot and the drum crosshead',
    'four foot screws and two crosshead screws','armour stand clamps beside the nose',
    (0,.42,0),(0,.44,0),'dark','forged aluminium',True)
sides('head','headlock',[(2.735,15.106),(2.865,15.106)],.55,16,.080,
      'join the side trusses to the crosshead',[rail,cross],.56)
sides('foot','footlock',[(x,z) for x,_,z in
      [world((e,0,-t)) for e in (.325,.374) for t in (.861,1.10)]],
      .55,16,.080,'hold both feet against the trusses',[rail,feet],.62)

# Head beam, nose rail and hoist crossbeam tie the open frame together.
# The straight pilot faces meet the inner sides of the two trusses.
crown = armour(677,'Crown beam','beam',
    [block(3.045,3.205,-.51,.51,14.810,14.98)],
    'carries the top cover and braces the trusses','four screws through the side trusses',
    'stand cross slide',v(0,0,.66),v(0,0,.65),'frame')
nose = armour(678,'Nose rail','nose',
    [block(3.78,3.97,-.51,.51,14.31,14.49)],
    'keeps the legs apart and supports the outer end panel','four screws through the side trusses',
    'two open saddles on the stand',v(.6,0,0),v(.62,0,0),'frame')
sides('rails','railbolts',[(3.08,14.914),(3.173,14.846),
      (3.835,14.38),(3.915,14.44)],.533,16,.065,'tie the open frame across the top',
      [rail,nose,crown],.72,sunk=True)

# Each leg carries a separate front or rear blade. The front foot ends
# 110 mm higher to leave room at full elbow bend.
legs = {}
for s,key,rise,depth,code in ((1,'front',.11,.84,679),(-1,'rear',0,.9,680)):
    a,b = sorted((s*.55,s*.59))
    leg = armour(code,key.capitalize()+' leg rib',key,
        [plate([(3.63,14.435),(3.96,14.435),(4.035,13.47+rise),
                (3.80,13.28+rise),(3.715,13.42+rise)],a,b)],
        'takes the tip load up to the nose rail','four screws in the side truss',
        'stand grips below the screw row',(0,s*.35,0),(0,s*.55,-.30),'dark')
    legs[s] = leg
    bolts(key,key+'lock',[point(x,s*.59,z) for x in (3.76,3.88) for z in (14.30,14.395)],
          (0,-s,0),12,.065,'fasten the leg rib to the side truss',[rail,leg],(0,s*.58,-.25))

# Elevate the skins on compression tubes. Each has a short pilot spigot
# which locates the plate as the bolts start. The pilot stop also limits
# compression of a replaceable anti-rattle ring under each panel.
def mounts(first,name,stem,points,hosts,a,b,thick,face,fast,sign=1,both=False):
    d = (0,sign,0)
    origins = [point(x,a*sign,z) for x,z in points]
    at = [tuple(c-e for c,e in zip(o,origins[0])) for o in origins]
    common = dict(at=at,mirror='y' if both else '',carry='hand',way=[(0,sign*.38,0)])
    def bore(h,r,ri,y):
        return rod(point(points[0][0],sign*y,points[0][1]),d,h,r,ri)
    spacer = add('AR-'+str(first),name+' pillar',stem+'pads',
        [bore(b-a-.004,.026,.0066,a),bore(.014,.011,.0066,b-.004)],
        'locates the panel and carries the clamp load','tubular spacer under the panel',
        'removable pins in the stand',made='turned aluminium',mat='frame',
        apart=(0,sign*.74,0),**common)
    add('AR-687@'+stem,'Panel cushion','rings' if both else stem+'pads',[bore(.004,.026,.0112,b-.004)],
        'stops the panel rattling on the pillar','rubber ring on the pilot',
        'a snug fit on the pilot',mat='rubber',made='rubber',apart=(0,sign*.84,0),**common)
    face.cut.extend(rod(point(x,(b-.002)*sign,z),d,.013,.0114) for x,z in points)
    kw = (stem,stem+'bolts')
    job = 'clamp the '+name.lower()+' and its pillars'
    if both:
        sides(*kw,points,b+thick,12,fast,job,[*hosts,face],1.18)
    else:
        bolts(*kw,[point(x,(b+thick)*sign,z) for x,z in points],neg(d),12,fast,
              job,[*hosts,face],(0,sign*1.18,0))
    # Fit the pillars and cushions before hanging the panel.
    P.remove(face)
    P.insert(P.index(spacer)+2,face)

face = armour(681,'Cheek panel','cheeks',
    [plate([(2.626,15.335),(3.323,15.34),(4.067,14.672),
            (4.067,14.30),(3.31,14.474),(2.626,14.803)],.74,.782)],
    'protects the upper chords and leaves the motors open','five screws through pillars',
    'hoist and stand pilot pins',(0,.6,0),(0,.98,0),'ivory','composite',True)
mounts(682,'Cheek','cheek',[(2.797,15.110),(3.016,14.954),(3.365,14.679),
    (3.625,14.475),(3.922,14.47)],[rail],.55,.74,.042,face,.260,both=True)

# Ochre visor strips nest on the ivory cheeks. The flange at the end
# turns over the outer edge. No brow fastener doubles as a panel screw.
visor = armour(683,'Brow strip','brows',
    [plate([(3.29,15.42),(3.47,15.42),(4.20,14.72),(4.20,14.39),
            (3.956,14.59),(3.434,15.04)],.782,.824),
     block(4.070,4.20,.51,.82,14.43,14.66)],
    'protects the top corner and breaks the sloping seam','three screws in the cheek',
    'side fingers on the stand',(0,.64,0),(0,1.4,.16),'ochre','composite',True)
sides('brow','browbolts',[(3.39,15.225),(3.676,14.93),(3.998,14.637)],.824,12,.070,
      'hold the replaceable brow strip',[visor,face],1.58)

for s,key,lift,edge,no in ((1,'toe',.11,.84,688),(-1,'heel',0,.90,691)):
    blade = armour(no,('Short' if s>0 else 'Long')+' skirt',key+'plate',
        [plate([(3.563,14.316),(4.126,14.19),(4.126,13.36+lift),
                (3.918,13.11+lift),(3.707,13.28+lift)],*sorted((s*edge,s*(edge-.04))))],
        'covers the leg without closing the driver lane','four screws through pillars',
        'hoist and stand pilot pins',(0,s*.55,0),(0,s*.97,-.26),'ivory','composite')
    mounts(no+1,('Short skirt' if s>0 else 'Long skirt'),key,
        [(x,z) for x in (3.812,3.925) for z in (14.102,13.69+lift)],
        [legs[s]],.59,edge-.04,.04,blade,round(edge-.56,3),s)
    shoe = armour(no+2,('Front' if s>0 else 'Rear')+' tip',key+'tip',
        [plate([(3.75,13.32+lift),(4.20,13.66+lift),(4.20,13.32+lift),
                (3.94,13.05+lift),(3.75,13.12+lift)],*sorted((s*edge,s*(edge+.04))))],
        'takes strikes at the lower corner','three flush screws into the skirt',
        'stand grips at the bottom seam',(0,s*.55,0),(0,s*1.28,-.52),'ochre','composite')
    bolts(key+'shoe',key+'tiplock',
          [point(x,(edge+.027)*s,z+lift) for x,z in ((3.801,13.316),(4.061,13.42),(3.947,13.217))],
          (0,-s,0),12,.055,'hold the corner shoe',[blade,shoe],(0,s*1.43,-.50),sunk=True)

# The crane uses four vertical sockets in the structural beams.
# A loose cover bolts around the sockets, leaving a path for the lift tools.
def roof(no,name,key,outline,columns,beam,top,seat):
    shafts = [point(x,y,seat) for x in columns for y in (-.36,.36)]
    carrying = cross if key=='roof' else beam
    axis, level = (2.76,15.216) if key=='roof' else (sum(columns)/2,top)
    eyes = [point(axis,y,level) for y in (-.21,.21)]
    carrying.cut.extend(rod(a,v(0,0,-1),.073,.012) for a in eyes)
    slab = armour(no,name,key,[plate(outline,-.694,.694)]+[
        rod(point(x,y,t),v(0,0,-1),t-top,.033) for x in columns for y in (-.36,.36)
        for t in [seat if key=='roof' else 15.349-(x-3.335)*.673/.713]],
        'bridges the trusses above the lifting sockets','four screws down to the beam',
        'stand fingers under the edges',v(0,0,.70),v(0,0,1.07),'ivory','composite',
        cut=[rod(a,v(0,0,1),.8,.036) for a in eyes])
    bolts(key,key+'lock',shafts,v(0,0,-1),16,round(seat-top+.04,3),
          'fix the cover to the beam',[slab,beam],v(0,0,1.34),sunk=True)
    slab.cut.extend(rod(a,v(0,0,1),.30,.020) for a in shafts)
    return eyes

lift_points = roof(694,'Top plate','roof',
    [(2.627,15.394),(3.329,15.394),(3.329,15.33),(2.627,15.33)],
    [3.080,3.17],crown,14.98,15.36)
lift_points += roof(695,'Sloping plate','slope',
    [(3.335,15.395),(4.048,14.722),(4.048,14.631),(3.335,15.304)],
    [3.805,3.924],nose,14.49,14.720)
seats = [(.34,s*.36,-t) for s in (-1,1) for t in (.80,1.16)]
add('W-24','M24 washer','dock',[rod(seats[0],X,.004,.022,.0123)],
    'spreads the screw load over the ear foot','clamped under the head',
    'on the loose screw',at=[tuple(a-b for a,b in zip(p,seats[0])) for p in seats],
    mat='steel',way=[(.14,0,0)],apart=(1.38,0,0),carry='pocket')
bolts('mount','dock',[(.344,f,z) for e,f,z in seats],neg(X),24,.080,
      'connect the pauldron to the M24 sleeves',[feet],(1.67,0,0),reach=1.68)

chin = armour(696,'Nose plate','chin',[block(3.97,4.026,.003,.48,14.287,14.62)],
    'closes the front of the nose rail','four screws from the end',
    'hoist jaws at the edges',v(.4,0,0),v(1.,0,0),'ivory','composite',True)
bolts('chin','chinlock',[point(4.026,y,z) for y in (-.36,.36) for z in (14.36,14.447)],
      v(-1,0,0),16,.090,'hold the nose plate',[chin,nose],v(1.29,0,0))


# Only bores crossing the canonical manufactured part belong in its
# source. For example just four of 28 flange screws meet one stave.
for item in P:
    item.cut[:] = [b for b in item.cut if any(
        all(b.lo[i]<a.hi[i] and b.hi[i]>a.lo[i] for i in range(3))
        for a in item.add)]

LATE = {'dock', 'chin', 'chinlock'}
pages = []
def page(key,title,control,tell,see,kind='build',extra=0):
    pages.append(Page(key,title,control,'robot' if key in LATE or key=='lift' else 'armour stand',
                      tell,see,kind=kind,extra=extra))

page('hoop','Inner hoop','hoist','Clamp the inner hoop.','Jaws close on both ends')
page('staves','Drum staves','slide','Fit all seven staves.','Seven pairs of tabs line up')
page('outer','Outer hoop','clamp','Fit the outer hoop.','Both seams close')
page('innerbolts','Inner flange','bolts','Bolt each stave to the inner hoop.','Fourteen yellow heads')
page('outerbolts','Outer flange','turn and bolt','Bolt each stave to the outer hoop.','Outer seam tight')
page('cross','Drum crosshead','hoist','Raise the crosshead to the hoop.','Lands face both trusses')
page('crosslock','Crosshead screws','bolt','Fasten the crosshead.','Four screws seated')
page('feet','Ear feet','locate','Pin both feet on the stand.','Four locators through the feet')
page('truss','Side trusses','hoist','Fit both side trusses.','The open webs face each other')
page('headlock','Truss heads','bolt','Bolt the trusses to the crosshead.','Both top corners flush')
page('footlock','Truss feet','draw tight','Secure the feet to the trusses.','Four heads down per foot')
page('beam','Crown beam','lower','Lower the crown beam between the trusses.','The cover threads face up')
page('nose','Nose rail','slide','Slide the nose rail into the stand.','Four corners meet the trusses')
page('railbolts','Cross screws','bolt','Bolt the rails between the trusses.','Eight heads flush')
for key,name in (('front','Front'),('rear','Rear')):
    page(key,name+' leg rib','lift','Clamp the '+key+' leg rib.','Rib on the truss')
    page(key+'lock',name+' leg screws','bolt','Fasten the '+key+' leg rib.','Four screws seated')
page('cheekpads','Cheek pillars','pin','Fit the cheek pillars.','Ten exposed pilots')
page('rings','Cheek cushions','press','Fit the cushions onto the cheek pillars.','Dark rings around the pilots')
page('cheeks','Cheek panels','hang','Hang both cheeks on the pillars.','Panels against the cushions')
page('cheekbolts','Cheek screws','bolt','Secure both cheeks.','Five screws each side')
page('brows','Brow strips','hook','Fit the brow strips over the cheeks.','Returns cover the end seam')
page('browbolts','Brow screws','bolt','Fasten the brow strips.','Six screws down')
for key,name in (('toe','Short'),('heel','Long')):
    skirt = name.lower()+' skirt'
    page(key+'pads',name+' pillars','pin','Fit the pillars and cushions for the '+skirt+'.','Pilots project')
    page(key+'plate',name+' skirt','hang','Hang the '+skirt+'.','Skirt over the rib')
    page(key+'bolts',name+' skirt screws','bolt','Secure the '+skirt+'.','Four screws down')
    page(key+'tip',name+' tip','hook','Fit the tip to the '+skirt+'.','Ochre covers the corner')
    page(key+'tiplock',name+' tip screws','bolt','Secure the tip on the '+skirt+'.','Three heads flush')
page('roof','Top plate','lower','Fit the top plate over the beam.','Lifting sockets visible')
page('rooflock','Top screws','bolt','Fasten the top plate.','Four heads flush')
page('slope','Sloping plate','hoist','Fit the sloping plate over the nose rail.','Outer sockets visible')
page('slopelock','Slope screws','bolt','Bolt the sloping plate down.','Four heads seated')
page('lift','Over the shoulder','crane','Lower the pauldron onto the ears.','The feet touch both ears','carry',85)
page('dock','Ear screws','socket wrench','Bolt both feet to the shoulder ears.','Four heads down before the sling goes slack')
page('chin','Nose plates','hang','Hang the two nose plates.','Centre seam straight')
page('chinlock','Nose screws','bolt','Bolt the nose plates to the rail.','Four heads seated')
SUB = Sub('pauldron','Open shoulder',(671,719),(-1,2.2,-1.02,1.02,-1.94,1.32),pages,P,view=(30,18))


def all_parts(pieces):
    return [q for p in pieces for q in p.placed]

def hardware():
    import bone
    failures = []
    # Check real material on each side of each receiving thread. This
    # catches floating screws which a pure clash check cannot detect.
    for screw,key,tool in drivers:
        for q in all_parts(P[:P.index(screw)]):
            if kit.meet(tool,q,budget=140):
                failures.append(('driver',key,q.key))
    for i,piece in enumerate(P):
        if not piece.pn.startswith(('H-','C-')):
            continue
        dia = int(piece.pn[2:4])*.001
        length = int(piece.pn[4:7])*.001
        for q in piece.placed:
            hd,sh = piece.add
            centre = lambda g:q.put(tuple((a+b)/2 for a,b in zip(g.lo,g.hi)))
            d = kit._unit(tuple(b-a for a,b in zip(centre(hd),centre(sh))))
            u,w = kit._basis(d)[1:]
            # A torque path is only useful if the head bears on material.
            under = tuple(x+(.001-length/2)*e for x,e in zip(centre(sh),d))
            for axis in (u,w,neg(u),neg(w)):
                probe = tuple(a+b*dia*.62 for a,b in zip(under,axis))
                if not any(all(l<t<r for l,t,r in zip(s.lo,probe,s.hi))
                           and s.depth(probe)>0 for s in all_parts(P[:i])):
                    failures.append(('head seat',piece.pn,tuple(round(x,3) for x in world(probe))))
                    break
            prior = all_parts(P[:i]) if piece.page!='dock' else all_parts(bone.P)
            for h in (.004,.013):
                tip = tuple(x+(length/2-h)*e for x,e in zip(centre(sh),d))
                for axis in (u,w,neg(u),neg(w)):
                    point_ = tuple(a+b*(dia/2+.0015) for a,b in zip(tip,axis))
                    if not any(all(l<t<r for l,t,r in zip(s.lo,point_,s.hi))
                               and s.depth(point_)>0 for s in prior):
                        failures.append(('thread',piece.pn,tuple(round(x,3) for x in world(point_)),h))
                        break
    assert not bone.ear_threads()
    # At each ear prove the drive hole, washer, sleeve and foot share
    # their centre and the faces meet at the bone's actual outer skin.
    ear = all_parts([p for p in bone.P if p.pn.startswith('AR-171')])
    sleeve = all_parts([p for p in bone.P if p.pn=='AR-173'])
    for _,y,z in seats:
        def depth(items,e,offset=0):
            return max(q.depth((e,y+offset,z)) for q in items)
        assert depth(ear,.2999,.025)>0 and depth(ear,.3001,.025)<0
        assert depth(sleeve,.264,.0122)>0 and depth(sleeve,.264,.0118)<0
        assert depth(feet.placed,.3001,.025)>0 and depth(feet.placed,.2999,.025)<0
    print(len(drivers),'drivers and screw seats checked',len(failures),'failures:',failures[:20])
    return failures

def elbow_sweep():
    sys.path.insert(0,os.path.join(kit.HERE,".."))
    import arm_fit
    # All points on the approved outer forearm and rear guard, at
    # five-degree increments, filtered through the actual fixed plates.
    fixed = all_parts(P)
    bends = 0
    hits = set()
    for roll in (-20,-10,0,20,42,60):
        s,c = math.sin(math.radians(roll)),math.cos(math.radians(roll))
        for g in range(0,126 if roll<0 else 141,5):
            bends += 1
            points = []
            for p in arm_fit.SKIN:
                t,e,f = arm_fit.fold(p,g)
                if t<=1.955:
                    points.append((e*c-f*s,e*s+f*c,-t))
            if not points:
                continue
            for q in fixed:
                x,y,z = q.lo
                ex,ey,ez = q.hi
                if any(q.depth((a,b,d))>0 for a,b,d in points if x<a<ex and y<b<ey and z<d<ez):
                    hits.add((roll,g,q.key))
    print(bends,'elbow poses,',len(arm_fit.SKIN),'skin points each, hits:',sorted(hits)[:10])
    return hits

def neighbours():
    """Socket as installed. Remove parked ring halves, represent the installed
    package by its entire barrel, including the 6 mm adjustment on the screws."""
    import bone, ring
    so,W,o = bone.chest()
    frame = all_parts([p for p in bone.P if p.pn not in bone.PINS]+list(ring.P))
    socket = []
    for p in so.P:
        if p.page in {'ringhalf','ringkeys','ringlip','hang','trial','dustcap'}:
            continue
        for q in p.placed:
            # The chest kit uses axis-aligned mirror flags.
            r = tuple(tuple(row[i]*q.flip[i] for i in range(3)) for row in R)
            socket.append(kit.Placed(p, point(*q.off), r, p.pn))
    socket.append(kit._Wall(convert(rod(C,so.U,.259,.483)),'retention'))
    return frame,socket

def motors(pose):
    back = tuple(motor.tilt(*pose,e) for e in (X,Y,Z))
    for g in range(3):
        A,off,out,*_ = motor.seat(g,*pose)
        yield from motor.placed(motor.OUTSIDE,kit._mm(back,A),kit._mv(back,off),out)

def hits(mine,others,moves=(O,),budget=200):
    errors = {}
    for a in mine:
        for b in others:
            if (a.key,b.key) in errors:
                continue
            # Slab filter for a rigid translation. Only ask the solid
            # checker about stations with overlapping boxes.
            x,y,z = (b.lo[i]-a.hi[i] for i in range(3))
            u,v_,w = (b.hi[i]-a.lo[i] for i in range(3))
            for off in moves:
                if x<off[0]<u and y<off[1]<v_ and z<off[2]<w and kit.meet(a,b,off,budget):
                    errors[a.key,b.key] = tuple(round(f,4) for f in off)
                    break
    return errors

def approach():
    frame,socket = neighbours()
    gates = frame+socket+list(motors((3.5,0,0)))
    payload = all_parts([p for p in P if p.page not in LATE])
    path = [tuple(a+b for a,b in zip((.3,0,0),v(0,0,.02*i))) for i in range(102,-1,-1)]
    path += [(.01*i,0,0) for i in range(29,-1,-1)]
    fails = hits(payload,gates,path)
    print('Shoulder approach at 18.5 degrees,',len(path),'positions, hits:',fails)
    return fails

def lift():
    # The two lower lift sockets are in the nose, the two higher in the crown.
    payload = all_parts([p for p in P if p.page not in LATE])
    masses = {}
    points = []
    for q in payload:
        if q.key not in masses:
            masses[q.key] = kit.weight(q.piece,3600)
        points.append((masses[q.key],world(kit.centre(q,1200))))
    mass = sum(m for m,_ in points)
    cg = tuple(sum(m*pos[i] for m,pos in points)/mass for i in range(3))
    print('Lift seats:',[tuple(round(j,3) for j in world(p)) for p in lift_points])
    print('Estimated payload %.0f kg, sampled mass centre'%mass,tuple(round(j,3) for j in cg))
    # Heads take rigid extensions to the same spreader above the roof.
    x0,x1 = (world(lift_points[k])[0] for k in (0,2))
    assert min(cg[0]-x0,x1-cg[0],.21-abs(cg[1])) > .10 and cg[2] < 15.394
    print('Static share per vertical stem (kg):', [round(mass*a*b) for a in
           ((x1-cg[0])/(x1-x0),(cg[0]-x0)/(x1-x0)) for b in
           ((.21-cg[1])/.42,(.21+cg[1])/.42)])
    return hits([kit._Wall(rod(p,v(0,0,1),1.2,.029),'lift stem') for p in lift_points],payload)


def lean():
    # Tilt the entire pauldron with the bone. Express each exposed
    # motor part in the moving frame, and the socket as fixed in the
    # 15-degree chest basis. The hub turns together with this basis.
    _,socket = neighbours()
    rest = kit.turned(O,Y,-3.5)[0]
    exposed = all_parts(P)
    failed = []
    for pose in motor.POSES:
        m = list(motors(pose))
        rot = tuple(motor.tilt(*pose,e) for e in (X,Y,Z))
        placed = [s.moved((kit._mm(rest,tuple(zip(*rot))),O)) for s in exposed]
        err = hits(exposed,m,budget=100)
        err.update(hits(placed,socket,budget=90))
        if err:
            failed.append((pose,err))
    print(len(motor.POSES),'leans, socket or motor contacts:',len(failed),failed[:3])
    return failed

if __name__=='__main__':
    if not kit.ONLY:
        assert all(0 < len(all_parts(SUB.on(g))) <= 18 or g.kind=='carry' for g in pages)
        assert not hardware()
        assert not lift()
        assert not elbow_sweep()
        assert not approach()
        assert not lean()
    kit.main(SUB)
