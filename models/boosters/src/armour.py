"""Pressed composite skins. The design uses convex solids to check each fold.
Join their surfaces edge for edge so the folds share vertices in Blender.
"""
import collections
import sys
sys.path.insert(0, "models/boosters/src")

from boosters import *
from curved import broken
from shells import DEEP, SK

PRESSED = '650 650-F 651 652 653 654 655 656 656-F 657 658 659 661 662 663'.split()


def panel(piece):
    """Return the single folded sheet, its outward direction and its flat datum.
    Leave ribs, lips and returns as their own solids for the normal union step.
    """
    faces = piece.add[0].faces
    origin = np.array(faces[1][0])
    normal = origin-faces[0][0]
    normal /= np.linalg.norm(normal)
    thick = SK[1]-SK[0]
    level = lambda v: round(float((np.array(v)-origin)@normal), 8)
    outer, cells, extra = [], [], []
    for cell in piece.add:
        surf = [f for f in cell.faces if all(level(v) in (0, -DEEP) for v in f)]
        if not surf or any(level(v) not in (0, -DEEP, -thick, -thick-DEEP) for f in cell.faces for v in f):
            extra.append(cell)
            continue
        assert len(surf) == 1
        outer.extend(surf)
        cells.append(cell)

    # Split a long edge where the corner cuts, windows or slot columns meet it.
    verts = np.unique(np.round([v for f in outer for v in f], 9), axis=0)
    use = collections.Counter()
    sewn = []
    for face in outer:
        loop = []
        for a, b in zip(face, face[1:]+face[:1]):
            a, b = np.array(a), np.array(b)
            d = b-a
            t = (verts-a)@d/(d@d)
            on = np.linalg.norm(verts-a-t[:, None]*d, axis=1) < 1.e-8
            which = np.where(on & (t > 1.e-6) & (t < 1.-1.e-6))[0]
            loop.append(tuple(a.round(9)))
            loop.extend(tuple(verts[i]) for i in sorted(which, key=t.__getitem__))
        for a, b in zip(loop, loop[1:]+loop[:1]):
            use[tuple(sorted((a, b)))] += 1
        sewn.append(loop)

    inside = lambda v: tuple(np.array(v)-thick*normal)
    fs = sewn + [[inside(v) for v in f] for f in sewn]
    fs += [[a, b, inside(b), inside(a)] for (a, b), n in use.items() if n == 1]
    skin = D.kit._hull([v for f in fs for v in f], lambda p: max(a.depth(p) for a in cells), fs)
    skin.spec = ('faces', fs)
    # Give rails a common volume with the inside of the wall during the
    # union. The extra 0.5 mm lies entirely inside the 4 mm sheet.
    for a in extra:
        if {level(v) for f in a.faces for v in f} == {-thick,-.0135}:
            a.spec = ('hull', [tuple(np.array(v)+normal*.0005) if level(v) == -thick else v
                               for f in a.faces[:2] for v in f])
    piece.add = [skin, *extra]
    return normal, origin


def press(r, o, normal, origin):
    """A cross break prevents the broad thin bay floors from oil-canning.
    Both faces follow the crown. The original bearing strips stay flat.
    """
    p = r.parts[o.name]
    if o.name in ('BP-650','BP-650-F','BP-653'):
        # Break the narrow bays by lifting the pressed metal on both
        # faces. The land at the mouth stays in the original skin plane.
        mesh = o.data
        bm = bmesh.new()
        bm.from_mesh(mesh)
        left = set(bm.faces)
        while left:
            faces = [left.pop()]
            for f in faces:
                for edge in f.edges:
                    for adj in edge.link_faces:
                        if adj in left:
                            left.remove(adj)
                            faces.append(adj)
            # The union can leave two back-to-back triangles on a former
            # internal edge. They enclose no solid and are lost at export.
            if len(faces) == 2 and set(faces[0].verts) == set(faces[1].verts):
                bmesh.ops.delete(bm, geom=faces, context='FACES')
        for v in bm.verts:
            pt = np.asarray(v.co)+p.at
            depth = float((origin-pt)@normal)
            if depth > .011 and depth < .017:
                # The two end returns and raised seam ribs are separate
                # from the bay floors, and must keep their bearing faces.
                if any(abs(depth-d)<.00020 for d in (DEEP, DEEP+SK[1]-SK[0])):
                    rise = .0056 if o.name=='BP-650' else .0032
                    v.co += Vector(normal)*(rise+.00065*math.cos((pt[2]+1.02)*7.1))
        bm.to_mesh(mesh)
        bm.free()
        mesh.update()
        assert is_closed(mesh), 'open shaped blank'
        if o.name == 'BP-650':
            r.plain(o.name,'The waist above the pressing lies flush below the axle disc','+X')
        broken(o,.00070,33,.095 if o.name=='BP-650-F' else .060)
        return
    bm = bmesh.new()
    bm.from_mesh(o.data)
    bmesh.ops.dissolve_limit(bm, angle_limit=.0002, verts=bm.verts[:], edges=bm.edges[:])
    bm.normal_update()
    for sign in (1, -1):
        z = -DEEP-(SK[1]-SK[0] if sign == -1 else 0)
        fields = [f for f in bm.faces if len(f.verts) >= 6 and
                  all(abs((np.asarray(v.co)+p.at-origin)@normal-z) < .0003 for v in f.verts)]
        if not fields:
            raise ValueError('missing bay floors')
        for f in fields:
            peak = min(.0075, .10*math.sqrt(f.calc_area()))
            made = bmesh.ops.poke(bm, faces=[f], center_mode='MEAN_WEIGHTED')
            for v in made['verts']:
                v.co += Vector(normal)*peak
    bm.to_mesh(o.data)
    bm.free()
    o.data.update()
    if o.name == 'BP-654':
        stiffener(r, o, normal, origin)
    if o.name == 'BP-656-F':
        # Stiffen the exposed edge below the bend strip, above the rib.
        z = -1.675
        y = origin[1] - (z-origin[2])*normal[2]/normal[1]
        corners = [(x,y-(a-z)*normal[2]/normal[1],a) for x,a in
                   ((.083,z), (.12,z-.012), (.338,z-.012), (.37,z),
                    (.338,z+.012), (.12,z+.012))]
        r.join(o,*[r.solid('chunk', [tuple(np.array(pt)+normal*t) for pt in corners for t in pair], on=o)
                   for pair in ((-.001,.0032),(-.003,-.0072))])
    if pieces(o.data) != 1:
        raise ValueError('disconnected sheet or rib')
    broken(o, .0008, 30, .055)



def rib(r, o):
    """Coin a pair of stiffening beads into the 8 mm strap.
    Stop short of the tube sockets, screw lugs and centre joint.
    """
    from shells import RIBS, ring2
    k, z, depth, *_ = RIBS[o.name[3:]]
    half = o.name.endswith('-F')
    outside = ring2(k, z, .0112)
    y = outside[1][1]-(depth['F']-.0112)/2
    reach = outside[1][0]-.092
    gap = .100 if half else .020
    tools = []
    def rail(p, q, radius, h):
        x, y = p
        e = (np.array(q)-p)/math.dist(p, q)
        side = np.array((-e[1], e[0]))
        def around(t, v):
            return tuple(np.array(p)+e*t+side*v)
        length = math.dist(p, q)
        loop = [around(t, v) for t, v in ((0,-radius*.45),(radius,-radius),(length-radius,-radius),
            (length,-radius*.45),(length,radius*.45),(length-radius,radius),(radius,radius),(0,radius*.45))]
        for s in (1, -1):
            tools.append(r.solid('prism', loop, 'z', *sorted((z+s*.003,z+s*(.004+h))), on=o))

    for sign in (1,) if half else (1,-1):
        rail((sign*gap,y), (sign*reach,y), .0105, .0034)
        a, b = outside
        d = (np.array(b)-a)/math.dist(a,b)
        along = lambda t: tuple((np.array(a)+t*d+np.array((-d[1],d[0]))*.032)*(sign,1))
        rail(along(.078), along(.158), .009, .0034)
        if math.dist(a,b)>.46:
            rail(along(.318), along(.392), .009, .0034)
    r.join(o, *tools)
    if o.name.startswith(('BP-641', 'BP-642')):
        bm = bmesh.new()
        bm.from_mesh(o.data)
        bmesh.ops.dissolve_limit(bm, angle_limit=.00015, verts=bm.verts[:], edges=bm.edges[:])
        bm.to_mesh(o.data)
        bm.free()
        o.data.update()
        broken(o, .0008, 42, .09)
    else:
        broken(o, .00085, 42, .026)



def lip_bridge(r, o):
    """Continue each bridge to the solid foot under its sleeve's bore."""
    import shells
    foot = np.array(shells.tubeline('low')[0])
    a = (foot[0], foot[1], -2.251)
    b = (foot[0]-.0012, foot[1]-.001, -2.240)
    signs = (1,) if o.name.endswith('-F') else (1,-1)
    r.join(o, *[r.solid('bar',(s*a[0], *a[1:]), (s*b[0], *b[1:]), .017, .007, on=o) for s in signs])
    broken(o, .0007, 36, .030)


def broad_crease(r, o):
    """A continuous folded corner with a stiffening land on each wing.
    Mitre both faces on the same edge and carry the bend over the neck return.
    """
    p = r.parts[o.name]
    # Outer and inner faces. References along the crease differ by the
    # thickness projected onto each surface. Share the bisector as a mitre.
    a, b, lip = [[np.array(f) for f in g.faces[:2]] for g in p.piece.add]
    rows = []
    for aa, bb, cc in zip(a,b,lip):
        # Keep the long wing that bears on the top rib exactly in plane.
        u,v,w = bb
        # Trim the free edge back along the wing. This opens the panel line
        # beside 657 and clears 644 on the 16 mm vertical seating stroke.
        w = w+.0065*(v-w)
        bottom = aa[0]+.010*(aa[1]-aa[0])
        rows.append([bottom, u, v, cc[2], cc[3], w])
    outer, inner = rows
    fs = []
    def band(a,b):
        for i in range(len(a)):
            fs.extend([[a[i-1],a[i],b[i]], [b[i],b[i-1],a[i-1]]])
    for i in range(6):
        fs.append([outer[i-1],outer[i],inner[i]])
        if i in (1,2):
            tip = inner[0] if i==1 else inner[2]
            edge = inner[1]+.079*(tip-inner[1])
            fs.extend([[outer[i-1],inner[i],edge],[outer[i-1],edge,inner[i-1]]])
        else:
            fs.append([outer[i-1],inner[i],inner[i-1]])
    for row in rows:
        fs += [[row[i] for i in q] for q in ((5,2,3),(5,3,4))]
    for ids, cell in [((0,1,5),a), ((1,2,5),b)]:
        # A thicker diagonal join on the inside keeps the bend supported.
        # Taper it away at the upper rib's land.
        triangle = [outer[i] for i in ids]
        mid = np.mean(triangle,axis=0)
        # Leave the inside against the upper rib. A shallow raised triangular
        # land stiffens the broad outer face clear of the screws.
        n = (cell[0][0]-cell[1][0])/.004
        edge = [mid+.61*(q-mid) for q in triangle]
        top = [mid+.53*(q-mid)+.0034*n for q in triangle]
        band(triangle,edge)
        band(edge,top)
        rim = [mid+.34*(q-mid)+.0034*n for q in triangle]
        floor = [mid+.28*(q-mid) for q in triangle]
        band(top,rim)
        band(rim,floor)
        fs.append(floor)
    u,w = inner[1],inner[5]
    bisector = ((a[1][0]-a[0][0])+(b[1][0]-b[0][0]))*.4
    foot = u+.022*(w-u)+bisector
    upper = u+.807*(w-u)+bisector
    stop = u+.853*(w-u)
    for side in (0,2):
        tip = inner[side]
        edge = u+.079*(tip-u)
        knee = edge+.735*(w-u)
        fs.extend([[tip, edge, knee],[tip,knee,w],[edge,foot,knee],
                   [knee,foot,upper],[w,knee,stop],[stop,knee,upper],[u,edge,foot]])
    r.plain(o.name, 'Continuous lands across the crease bear on the upper rib', '-X -Y')
    r.swap(o,build(('faces',fs),p.at))
    r.holes(o)
    broken(o,.0009,37,.04)


def stiffener(r, o, normal, origin):
    """A wear land beside the latch, clear of the groove and the grip cups."""
    # Leave a full seat round each fin stud on the seam at Y 70.
    lands = [(-2.228,-1.905,.070),(-1.786,-1.596,.119)]
    for z0,z1,s in lands:
        d = .014
        pts = [(s-d,z0+.032),(s,z0),(s+d,z0+.032),(s+d,z1-.032),(s,z1),(s-d,z1-.032)]
        points = []
        for y,z in pts:
            x = origin[0]-((z-origin[2])*normal[2]+(y-origin[1])*normal[1])/normal[0]
            points.extend([tuple(np.array((x,y,z))+normal*h) for h in (-.001,.0034)])
        r.join(o,r.solid('chunk',points,on=o))
    r.plain(o.name, 'The upright seam foot and its rail seat across the inside', '-X')


def shape(name, pick=None):
    # This strip is used in one orientation, the mirror of the right-hand
    # construction drawing. Bake that mirror into the single source mesh.
    if 'BP-652-T' in D.RUN[name]:
        (_, q), = D.of('BP-652-T')
        part = q.piece
        part.add = D.kit._put(part.add, (q.rot, q.off))
        part.cut = D.kit._put(part.cut, (q.rot, q.off))
        part.way = [q.turn(t) for t in part.way]
        D.kit.Placed.__init__(q, part, (0,0,0))
    directions = {}
    for key in pick or D.RUN[name]:
        if key[3:] in PRESSED:
            for p in {q.piece for _, q in D.of(key)}:
                directions[p] = panel(p)
    r = Run(name, pick)
    for key, part in r.parts.items():
        # The corner and lips have deliberate bridge work below.
        if not part.sound and key not in ('BP-647', 'BP-647-F', 'BP-660'):
            r.bad.append(key+' has unjoined design solids')
        if part.piece in directions:
            r.shape(key, lambda o: press(r, o, *directions[part.piece]))
        elif key[3:] in ('641', '641-F', '642', '642-F', '643', '644', '645', '646'):
            r.shape(key, lambda o: rib(r,o))
        elif key == 'BP-660':
            r.shape(key, lambda o: broad_crease(r,o))
        else:
            notes = {'647': 'Extruded groove, double sleeve and two diagonal bridges',
                     '647-F': 'Half groove, sleeve, bridge and cheek for the tongue screw',
                     '652-G': 'The liner seats continuously against both 3 mm walls',
                     '652-T': 'The long tongue must fit the matching groove throughout',
                     '664': 'Eleven pitched louvres join the corner-cut tray and snap rim'}
            if key[3:] in notes:
                r.as_drawn(key, notes[key[3:]])
                if key in ('BP-647','BP-647-F'):
                    r.shape(key, lambda o: lip_bridge(r,o))
                else:
                    if key == 'BP-664':
                        r.plain(key,'The continuous dark back shields the slot', '-X')
                    r.shape(key, lambda o: broken(o,.00065,38,.032))
        if pieces(r[key].data) != 1:
            r.bad.append(key+' needs joining into a single connected part')
    return r


if __name__ == '__main__':
    name, *pick = sys.argv[sys.argv.index('--')+1:]
    r = shape(name, ['BP-'+n for n in pick] or None)
    if pick:
        bad = r.bad[:]
        for key in r.parts:
            bad.extend(r.check(key, r[key].data))
        print(*bad, sep='\n')
        ended(bad)
    else:
        r.finish(sheet=False)
