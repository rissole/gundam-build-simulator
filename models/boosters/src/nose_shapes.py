"""Nose intake and cage. Dimensions in the booster's own metres."""
import sys
sys.path.insert(0, 'models/boosters/src')

from boosters import *
from curved import broken
import nose as N


def hoop(part, i):
    """One rolled blank from lip to lip, using the analytical bend and
    changing corner radii of nose.gore. Join the returns edge to edge.
    """
    a, b = ((N.J[1]+.0002,.9999), (N.J[0]+.0002,N.J[1]-.0002), (.0001,N.J[0]-.0002))[i]
    def section(t, g):
        x, h, r, k = N.sec(t)
        row = []
        for j, (sx, sy) in enumerate(((1,1),(-1,1),(-1,-1),(1,-1))):
            for n in range(17):
                w = math.pi*(j+n/16)/2
                row.append((sx*(x-k)+(k+g)*math.cos(w), *N.A3(t,r+sy*(h-k)+(k+g)*math.sin(w))))
        return row

    def skin(t0, t1, g):
        return [section(t0+(t1-t0)*n/10, g) for n in range(11)]

    outer = skin(a+N.lip, b-N.lip if i else b, .003)
    profile = skin(a,b,0)
    if i:
        profile += [section(b,.014),section(b-N.lip,.014)]
    profile.extend(reversed(outer))
    profile.extend([section(a+N.lip,.014),section(a,.014)])
    fs = []
    for row, other in zip(profile,profile[1:]+profile[:1]):
        for j in range(len(row)):
            fs += [[row[j-1],row[j],other[j]], [other[j],other[j-1],row[j-1]]]
    cells = part.add[:3 if i else 2]
    duct = D.kit._hull([v for row in profile for v in row],lambda p: max(a.depth(p) for a in cells),fs)
    duct.spec = ('faces',fs)
    part.add = [duct]+part.add[len(cells):]


def clipped(a,b,c,d,k):
    return [(a+k,c),(b-k,c),(b,c+k),(b,d-k),(b-k,d),(a+k,d),(a,d-k),(a,c+k)]


def floor(r, o):
    """Leave a full collar beneath the flange and full pads at each post."""
    patches = []
    for s in (-1,1):
        for t in (-1,1):
            patches += [[(s*x,t*y) for x,y in clipped(.59,.805,.060,.226,.022)],
                        [(s*x,t*y) for x,y in clipped(.132,.372,.575,.696,.024)]]
    r.cut(o,*[r.solid('prism', q,'z',a,b,on=o) for q in patches
              for a,b in ((2.267,2.274),(2.281,2.288))])
    broken(o,.0028,40,.06)


def arch(r, o):
    """Paired forgings with relieved webs between lifting pads."""
    patches = []
    for s in (-1,1):
        patches += [[(s*x,z) for x,z in clipped(.861,.889,3.46,3.57 if s<0 else 3.82,.010)]]
        q = clipped(.17,.406,.030,.107,.014)
        patches += [[(s*x,4.0725+.3702*s*x-z) for x,z in q]]
    r.cut(o,*[r.solid('prism',q,'y',a,b,on=o) for q in patches
              for a,b in ((.317,.3234),(.3296,.336))])
    broken(o,.0018,40,.030)


def cage_rib(r, o):
    """Pressed stiffeners end before the stringers."""
    q = clipped(.882,.902,-.255,.255,.008)
    r.join(o,*[r.solid('prism',q,'z',a,b,on=o) for a,b in ((2.3385,2.343),(2.347,2.3515))])
    broken(o,.0009,42,.08)


def grille(r, o):
    # Continuous ledges along the front, clear of screw sockets and tabs.
    side = o.name == 'BP-605'
    r.plain(o.name,'The continuous back land holds the wire screen','-Y')
    tools = []
    def field(axis,lo,hi,a,b,c,d):
        tools.append(r.solid('prism',clipped(a,b,c,d,.009),axis,lo,hi,on=o))
    if side:
        field('y',.8869,.896,.58,.637,2.539,3.521)
        field('x',.6669,.675,.826,.864,2.592,3.468)
        field('x',.525,.5331,.829,.861,2.59,3.47)
        for sign in (-1,1):
            # The chamfer itself is the continuation of the narrow groove.
            tools.append(r.solid('chunk',[(x,.845+t,3.030+sign*(1.13-x+h))
                         for x in (.563,.657) for t in (-.017,.017)
                         for h in (-.005,.002)],on=o))
    else:
        field('y',.8869,.896,-.485,.485,3.506,3.576)
        field('z',3.6069,3.616,-.485,.485,.829,.861)
        for a,b in [(-.49,-.349),(-.291,-.029),(.029,.291),(.349,.49)]:
            field('z',3.464,3.474,a,b,.829,.861)
    r.cut(o,*tools)
    broken(o,.002,40,.055)


def vane(r,o):
    """Taper the leading edge and leave a thick root under each tongue."""
    q = [(-.018,.850),(.018,.850),(.037,.895),(.030,.932),(.017,.962),
         (.009,.969),(-.009,.969),(-.017,.962),(-.030,.932),(-.037,.895)]
    x = r.parts[o.name].q.off[0]
    q = [(u+x,v) for u,v in q]
    r.swap(o,r.solid('prism',q,'z',2.63,3.43,on=o))
    r.join(o,r.solid('box',x-.020,x+.020,.840,.860,2.57,3.49,on=o))
    broken(o,.002,40,.045)


def cheek_rib(r,o):
    """Reinforce the cheek's cantilever without invading either screw seat."""
    r.cut(o,*[r.solid('prism',clipped(.932,.945,a,b,.005),'y',.370,.3782,on=o)
               for a,b in ((3.075,3.220),(3.280,3.848))])
    broken(o,.001,40,.037)


def louvre(r,o):
    """A stiffened edge behind the blade. Pivot and crank are untouched."""
    phi = math.radians(-9)
    # Alternating pressure-side and suction-side scallops stay inside
    # the existing sweep, leaving a minimum wall of 4.9 mm.
    for offset,s in ((-.045,1),(0,-1),(.045,1)):
        pts = []
        for u,v in clipped(-.37,.426,offset-.013,offset+.013,.01):
            for t in (.0009*s,.007*s):
                pts.append((u,N.VQ+t*math.cos(phi)-v*math.sin(phi),N.PIV[0]+t*math.sin(phi)+v*math.cos(phi)))
        r.cut(o,r.solid('chunk',pts,on=o))
    broken(o,.00085,40,.05)


def fold(cells):
    """Mitre adjacent wings at their common edge, retaining the two surfaces
    on each side of the fold. The drawing stops short of these seams.
    """
    pairs, faces, count = [], [], {}
    for cell in cells:
        ids = []
        for a,b in zip(*cell.faces[:2]):
            i = next((i for i,p in enumerate(pairs) if math.dist(p[1],b)<.0045),None)
            if i is None:
                i = len(pairs)
                pairs.append([np.array(a),np.array(b)])
            else:
                pairs[i] = [(x+y)*.5 for x,y in zip(pairs[i],(a,b))]
            ids.append(i)
        faces.append(ids)
        for a,b in zip(ids,ids[1:]+ids[:1]):
            k = tuple(sorted((a,b)))
            count[k] = count.get(k,0)+1
    fs = []
    for ids in faces:
        for j in (0,1):
            q = [pairs[i][j] for i in ids]
            fs.extend([[q[0],q[i-1],q[i]] for i in range(2,len(q))])
    for (a,b),n in count.items():
        if n == 1:
            u,v = pairs[a]
            x,y = pairs[b]
            fs.extend([[u,v,y],[u,x,y]])
    return fs


def bead(r, o, face, amount=.00345, scale=.60, inside=False):
    """A shallow raised land, tapered into a drawn skin."""
    u, v = (np.array(f) for f in face.faces[:2])
    if inside:
        u,v = v,u
    n = v[0]-u[0]
    n /= np.linalg.norm(n)
    centre = np.mean(v,axis=0)
    vertices = [tuple(centre+(p-centre)*s+n*h) for p in v
                for h,s in ((-.0008,scale), (amount,scale-.070))]
    return r.solid('chunk', vertices,on=o)


def skin_panel(r,o,n):
    p = r.parts[o.name]
    add = p.piece.add
    tools = []
    if n in (617,618,620,621,622):
        wing = add[:6] if n in (620,621) else add[:3]
        r.swap(o,build(('faces',fold(wing)),p.at))
        # The narrow return folds under the separate end skins.
        if n in (620,621):
            for i in (6,8):
                lip = add[i:i+2]
                r.join(o,build(('faces',fold(lip)),p.at))
                # Join the lip at its root by a narrow fold down from
                # the last edge. Leave all 25 mm under the end panel.
                root = lip[0].faces[0][0]
                end = max(lip[1].faces[0][1:],key=lambda q:abs(q[0]))
                edge = np.array([root,end])
                direction = -1 if n == 620 else 1
                bridge = [tuple(q+(direction*x,0,z)) for q in edge
                          for x,z in ((.002,.001),(-.010,.0005),(-.010,.0065),(.002,.002))]
                r.join(o,r.solid('chunk',bridge,on=o))
        if n in (617,618):
            # Keep the post and arch seats behind and the two screw columns.
            # Short inside stiffeners between pairs of cage ribs.
            sign = 1 if n == 617 else -1
            for z in (2.49, 2.87, 3.22):
                q = clipped(-.226,.226,z-.032,z+.032,.024)
                tools.append(r.solid('prism',q,'x',*sorted((sign*.9136,sign*.918)),on=o))
            tools += [bead(r,o,cell,.00235 if n==617 and i==1 else .00345,scale=.60 if i==1 else .50) for i,cell in enumerate(wing)]
        else:
            r.plain(n,'Keep the inside land continuous where the roof sits on its supports',
                    {620:'-X',621:'+X',622:'-Y'}[n])
            tools = [bead(r,o,cell,.0036,.56) for cell in wing]
            if n == 620:
                tools += [bead(r,o,wing[i],.0032,.33,inside=True) for i in (0,1,4,5)]
        r.join(o,*tools)
        r.holes(o)
    elif n == 623:
        # Symmetric raised lands either side of the lifting-eye slot.
        for sign in (-1,1):
            q = clipped(.202,.543,-.235,.235,.052)
            for low,high in ((-.008,-.003),(-.0005,.004)):
                v = D.kit._put(D.kit.prism([(sign*x,y) for x,y in q],'z',low,high),N.tilt)
                tools.append(build(D.solid(v),p.at))
        r.join(o,*tools)
    elif n == 625:
        # One calm, clipped field. The rib holds the rim at both ends.
        q = clipped(-.190,.190,3.095,3.81,.078)
        r.plain(n, 'The inside bears on both slotted cheek ribs', '-X')
        r.join(o,r.solid('prism',q,'x',.954,.9585,on=o))
    elif n == 626:
        r.join(o,*[bead(r,o,a,scale=.55) for a in add[:3]],bead(r,o,add[0],.003,.36,inside=True))
    broken(o,.0009,40,.035)


def shape(name):
    for i, key in enumerate(('BP-601','BP-602','BP-603')):
        if key in D.RUN[name]:
            hoop(D.first(D.of(key))[1].piece,i)
    r = Run(name)
    functions = {591:floor,596:arch,599:cage_rib,605:grille,606:grille,607:vane,611:louvre,624:cheek_rib}
    for key, part in r.parts.items():
        n = int(key[3:])
        if n in (601,602,603):
            r.as_drawn(n, 'Rolled elbow with continuous 3 mm wall and folded returns shaped to the spring clips')
            if n == 601:
                # The flange ends a millimetre before the heel of the bend.
                r.join(r[n],r.solid('rod',(0,0,2.298),N.Z,.0035,.5028,r0=.5004,on=r[n]))
        elif n in functions:
            r.shape(n,lambda o: functions[n](r,o))
        else:
            r.shape(n,lambda o: skin_panel(r,o,n))
        if pieces(r[key].data) != 1:
            r.bad.append(key+' needs joining into one solid')
    return r


if __name__ == '__main__':
    run = sys.argv[sys.argv.index('--')+1]
    shape(run).finish(sheet=False)
