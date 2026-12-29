"""Mask shell, vent collars, cheek trays and hinge hardware."""
import sys
sys.path.insert(0, 'models/head/src')
from head import *
import math

r = Run('head_mask')

P = dict(A=(49,865,16448), B=(62,910,16300), C=(126,998,16188),
         D=(128,930,15731), E=(130,860,15696), F=(200,800,16200),
         G=(200,800,15746), H=(105,730,16447), I=(280,763.2,15696),
         J=(500,662,15708), K=(655,590.7,15720), L=(655,590.7,16336),
         M=(812,517.5,15720), X=(812,517.5,16319), T=(115,730,16300), N=(812,427,15720), Y=(812,427,16319))
P = {k: np.array(v, float)/1000 for k,v in P.items()}


def shell(o):
    # Make one skin with shared corners, including both prismatic returns.
    half = ['ABF','AFH','HFT','BCF','CDG','CGF','DEG','EIG','FGIJKL','LKMX','XMNY']
    net = [[(c,s) for c in face] for s in (1,-1) for face in half]
    net += [[(a,1),(b,1),(b,-1),(a,-1)] for a,b in ('AB','BC','CD','DE')]
    outside = {(c,s): p*[s,1,1] for c,p in P.items() for s in (1,-1)}
    normals = {key: [] for key in outside}
    for f in net:
        a,b,c = [outside[key] for key in f[:3]]
        normal = np.cross(b-a,c-a)
        normal /= np.linalg.norm(normal)
        if normal @ (a-[0,.30,16.05]) < 0:
            normal = -normal
        for key in f:
            normals[key].append(normal)

    def back(key):
        c,s = key
        x,y,z = outside[key]
        if c in "FG":
            return (x-s*.026,y-.00124,z)
        if c in 'HT':
            return (x-s*.029,y+.005,z)
        if c in 'KL':
            return (x,y-.0132,z)
        if c in 'IJ':
            return (x,y-.0132,z)
        if c in 'MXNY':
            return (x-s*.008,y-(.005 if c in 'MX' else 0),z)
        n = np.array(normals[key])
        return outside[key] - np.linalg.pinv(n,rcond=.12) @ np.full(len(n),.012)

    bm = bmesh.new()
    front = {k: bm.verts.new(r.local(o,p)) for k,p in outside.items()}
    rear = {k: bm.verts.new(r.local(o,back(k))) for k in outside}
    # Keep the rear face planar across both sets of screw seats. The two
    # narrow transitions run out to the nose and the start of the return.
    seams = {}
    for s in (1,-1):
        def seam(c,d,x):
            v,w = rear[c,s],rear[d,s]
            fraction = (x-s*(v.co+o.location).x)/(s*(w.co-v.co).x)
            point = bm.verts.new(v.co.lerp(w.co,fraction))
            seams[frozenset(((c,s),(d,s)))] = point
            return point

        a,b,i,j,k,l = [rear[c,s] for c in 'FGIJKL']
        # Extend the top slope to the new inboard arris before bevelling.
        a.co.z -= .026 * .136 / .455
        top = seam('F','L',.265)
        end = seam('J','K',.650)
        corner = bm.verts.new(a.co.lerp(l.co,(.650-.174)/(.655-.174)))
        # Both subdivisions on F-L are shared by the edge cap.
        seams[frozenset((('F',s),('L',s)))] = (top,corner)
        a.co.y += .006
        b.co.y += .006
        k.co.y += .002
        l.co.y += .002
        bm.faces.new([a,b,i,top])
        bm.faces.new([top,i,j,end,corner])
        bm.faces.new([corner,end,k,l])

    for f in net:
        bm.faces.new([front[k] for k in f])
        if f[0][0] != 'F':
            bm.faces.new([rear[k] for k in reversed(f)])
    for f in net:
        for a,b in zip(f,f[1:]+f[:1]):
            if len(bm.edges.get((front[a],front[b])).link_faces) == 1:
                mid = seams.get(frozenset((a,b)))
                extra = list(mid) if isinstance(mid,tuple) else [mid] if mid is not None else []
                bm.faces.new([front[a],front[b],rear[b],*extra,rear[a]])
    bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
    bm.normal_update()
    for s in (1,-1):
        for edge in ('FG','AB','BC','CD','DE','HT','TF','FL','EI','IJ','JK','KM','MX','NY'):
            e = bm.edges.get(tuple(front[c,s] for c in edge))
            e.select = True
        for c in 'BCD':
            bm.edges.get((front[c,s],front[c,-s])).select = True
    # Expose steel on the narrow front and upper bevels. The common
    # skin pass adds the same wear and grain as on the brow and crest.
    o.data.materials.append(r.stuff('K.Steel'))
    bevel = bmesh.ops.bevel(bm,geom=[e for e in bm.edges if e.select],
                            offset=.0045,segments=1,affect='EDGES')
    for face in bevel['faces']:
        c = face.calc_center_median()+o.location
        if (abs(c.x) < .135 and c.y > .850) or (c.z > 16.19 and abs(c.x) < .655):
            face.material_index = 1
    # Rear free edges use a narrower break to keep the seat on the side.
    bm.normal_update()
    rim = []
    for s in (1,-1):
        for c,d in ('FL','LX','XY','YN','NM','MK','JK','JI'):
            mid = seams.get(frozenset(((c,s),(d,s))))
            extra = list(mid) if isinstance(mid,tuple) else [mid] if mid is not None else []
            chain = [rear[c,s],*extra,rear[d,s]]
            rim.extend(bm.edges.get((u,v)) for u,v in zip(chain,chain[1:]))
    bmesh.ops.bevel(bm,geom=[e for e in rim if e],offset=.002,segments=1,affect='EDGES')
    bmesh.ops.triangulate(bm,faces=list(bm.faces))
    assert all(e.is_manifold for e in bm.edges), 'Open seam on mask'
    me = bpy.data.meshes.new('mask')
    bm.to_mesh(me)
    bm.free()
    r.swap(o,me)


def muzzle(z):
    return .998-(16.188-z)*68/457


def mask(o):
    shell(o)
    chin = [(s*x,y,z) for s in (1,-1) for x,y in
            ((.130,.855),(.280,.7582),(.280,.660)) for z in (15.696,15.708)]
    r.join(o,r.solid('chunk',chin,on=o))
    for z,sign in ((15.696,1),(15.708,-1)):
        r.cut(o,r.solid('prism',[(.660+y,z+sign*d) for y,d in
                  [(-.001,-.001),(.003,-.001),(-.001,.003)]],'x',-.281,.281,on=o))
    for s in (-1,1):
        for a,b in [((.280,15.696),(.500,15.708)),((.500,15.708),(.655,15.720))]:
            lip = [(.004,0),(.053,0),(.055,.002),(.055,.008),(.053,.010),(.004,.010)]
            r.join(o,loft(o,[[(s*x,.892-.46*x-d,z+dz) for d,dz in lip] for x,z in (a,b)]))
    # The two webs are shared. Keep all metal inside the tested envelope.
    r.join(o,r.solid('chunk',[(x,muzzle(z)-d,z) for x in (-.105,.105)
                     for z in (15.776,16.165) for d in (.004,.042)],on=o))

    def octagon(x,k):
        left,right = x-.019-k,x+.019+k
        bottom,top = 15.786-k,16.155+k
        c = .004+k*(2-math.sqrt(2))
        return [(left+c,bottom),(right-c,bottom),(right,bottom+c),(right,top-c),
                (right-c,top),(left+c,top),(left,top-c),(left,bottom+c)]

    for x in (-.076,0,.076):
        r.cut(o,r.solid('prism',octagon(x,0),'y',.80,1.05,on=o))
        r.cut(o,r.solid('chunk',[(u,muzzle(z)-d,z) for d in (-.002,.006)
                        for u,z in octagon(x,.005-d)],on=o))
    # Hang the liner off the top return, leaving the three throats open.
    fold = [(.007,16.163),(.057,16.163),(.060,16.166),
            (.060,16.171),(.058,16.173),(.007,16.173)]
    r.join(o,r.solid('prism',[(muzzle(z)-d,z) for d,z in fold],'x',-.109,.109,on=o))
    rim = [(-.111,.056),(.111,.056),(.113,.058),(.113,.060),
           (.111,.062),(-.111,.062),(-.113,.060),(-.113,.058)]
    r.join(o,loft(o,[[(x*k,muzzle(z)-.059-(d-.059)*scale,z) for x,d in rim]
                     for z,k,scale in ((15.768,.982,.30),(15.770,1,1),(16.168,1,1),(16.170,.982,.30))]))
    r.paint(o,'K.Rubber',lambda c,m: abs(c.x)<.114 and 15.767<c.z<16.174 and
            .043 < muzzle(c.z)-c.y < .063)
    # The first three design tools are rectangular slot blanks. Cut just
    # the fasteners here so the octagonal corners remain intact.
    part = r.parts[o.name]
    for tool in bores(part.piece)[3:]:
        r.cut(o,part.face(build(tool,part.home,True,0)))
    r.paint(o,'K.Rubber',lambda c,m: abs(c.x)<.096 and 15.785<c.z<16.156 and
            abs(m.y)<.5 and .0068 < muzzle(c.z)-c.y < .043)


def loft(o, rings):
    """Solid through matching outlines in robot coordinates."""
    bm = bmesh.new()
    loops = [[bm.verts.new(r.local(o, p)) for p in ring] for ring in rings]
    bm.faces.new(loops[0])
    bm.faces.new(loops[-1])
    for a, b in zip(loops, loops[1:]):
        for i in range(len(a)):
            bm.faces.new((a[i-1], a[i], b[i], b[i-1]))
    bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
    bmesh.ops.triangulate(bm, faces=list(bm.faces))
    mesh = bpy.data.meshes.new('fold')
    bm.to_mesh(mesh)
    bm.free()
    return mesh


def cheek(o):
    outline = [(.375,16.174),(.718,16.285),(.750,15.956),(.505,15.752),(.342,15.919)]
    slope = math.hypot(.46,1)
    normal = np.array([.46,1,0])/slope
    q = np.array(outline)*[slope,1]
    edges = np.roll(q,-1,axis=0)-q
    inward = edges[:,::-1]*[1,-1]/np.linalg.norm(edges,axis=1)[:,None]
    bisect = inward+np.roll(inward,1,axis=0)
    mitre = bisect/(bisect*inward).sum(axis=1)[:,None]

    def inset(k,d):
        return [np.array([x/slope,.892-.46*x/slope+1.10*d,z]) for x,z in q+k*mitre]

    rings = [(.002,.022),(0,.024),(0,.044),(.012,.056)]
    r.swap(o,loft(o,[inset(k,d) for k,d in rings]))
    r.cut(o,loft(o,[inset(k,d) for k,d in [(.007,.021),(.010,.024),(.010,.040),(.039,.048)]]))
    for x,z in D.face.CB:
        p = np.array([x,.892-.46*x,z])
        # Turn each sleeve and its foot together to avoid coincident caps.
        profile = [(.022,0),(.022,.0124),(.0236,.014),(.042,.014),(.049,.021),(.049,0)]
        r.join(o,build(('turn',tuple(p),tuple(normal),profile,12),r.parts[o.name].at))
    corners = inset(.040,.056)
    # Three dark rims surround the player's low heads. The two fixed
    # heads share their silhouette, with a hex socket in the centre.
    for i,q0 in zip((0,1,3),D.face.CB):
        corners[i] = np.array(D.face.cs(q0,.056)[0])
    for i,b in enumerate(corners):
        profile = [(-.001,0),(-.001,.014),(.002,.014),(.004,.012),(.004,0)]
        r.join(o,build(('turn',tuple(b),tuple(normal),profile,16),r.parts[o.name].at))
        if i in (2,4):
            r.cut(o,r.solid('rod',tuple(b+.005*normal),tuple(-normal),.0045,.005,m=6,on=o))
    r.holes(o)
    # The reference has tiny dimples between the corners, no raised rings.
    for i,b in enumerate(corners):
        a = corners[i-1]
        for t in (.25,.50,.75):
            centre = (1-t)*a+t*b
            r.cut(o,r.solid('rod',tuple(centre+.001*normal),tuple(-normal),
                            .0025,.006,r2=.003,m=8,on=o))
    r.paint(o,'K.Frame',lambda c,m: any(np.linalg.norm(np.array(c)-b)<.0145
                                     and (np.array(c)-b)@normal > -.005 for b in corners))


def breaks(o, rules):
    """Bevel selected connected edges together, so their corners share a mitre."""
    bm = bmesh.new()
    bm.from_mesh(o.data)
    bmesh.ops.dissolve_limit(bm, angle_limit=.001, verts=list(bm.verts), edges=list(bm.edges))
    bm.normal_update()
    for width, select in rules:
        edges = [e for e in bm.edges if e.is_manifold and e.calc_face_angle_signed(0) > .45
                 and select(*(v.co+o.location for v in e.verts))]
        if edges:
            bmesh.ops.bevel(bm, geom=edges, offset=width, segments=1, affect='EDGES')
            bm.normal_update()
    bmesh.ops.triangulate(bm, faces=list(bm.faces))
    bm.to_mesh(o.data)
    bm.free()


def fork(o):
    x0, y0, levels = .650, .892-.46*.650-.012*1.10-.030, (15.970,16.116)
    r.body(o)
    # Break convex edges before machining the shallow side pockets.
    def rim(a,b):
        return (a-b).length > .005 and (abs(a.z-b.z) < .00001 or a.x < .576)

    breaks(o, [(.003, rim)])
    # The outside of the spine continues down the front of both arms.
    x, y = x0, .892-.46*x0-.0122*1.10
    r.cut(o, r.solid('prism', [(x-.006,y+.003),(x+.003,y-.006),
                              (x+.009,y+.008),(x-.006,y+.008)],
                     'z',levels[0]-.030,levels[1]+.030,on=o))
    for u,i in ((.622,1),(x0,-1)):
        for j in (1,-1):
            if u == x0 and j == 1:
                continue
            v = .892-.46*u-1.10*(.0122+(.016 if j < 0 else 0))
            r.cut(o,r.solid('prism',[(u+i*a,v-.46*i*a-j*b) for a,b in
                     [(-.001,-.001),(.004,-.001),(-.001,.004)]],
                     'z',levels[0]+.024,levels[1]-.024,on=o))
    for z in levels:
        # Break the exposed ends of the arm at the barrel shoulders.
        for y,cut in [(.452,[(-6,3),(6,0),(6,-7),(-6,-7)]),
                      (.488,[(-6,9),(.3,-2.6),(.3,9)])]:
            r.cut(o,r.solid('prism',[(.742+dx/1000,y+dy/1000) for dx,dy in cut],
                            'z',z-.026,z+.026,on=o))
        for side in (-1,1):
            a = np.array([x0,y0+(.030 if side > 0 else 0)])
            b = np.array([.742,.470+.018*side])
            along = (b-a)/np.linalg.norm(b-a)
            normal = np.array([-along[1],along[0]])*side
            if side == 1:
                for dz in (-1,1):
                    r.cut(o, loft(o, [[(*(p+normal*d),z+dz*(.025+e)) for d,e in
                          [(-.004,.001),(.001,-.004),(.001,.001)]]
                          for p in (a+.002*along,b-.008*along)]))
            # The lower inboard face and the underside drive the hook.
            if z == levels[0] and side < 0:
                continue
            r.cut(o, r.solid('chunk', [(*(p+normal*d),z+dz)
                  for p in (a+.008*along,b-.016*along)
                  for d in (-.004,.002) for dz in (-.017,.017)], on=o))
    r.holes(o)
    for z in levels:
        for sign in (-1,1):
            r.cut(o,r.solid('rod',(.770,.470,z+sign*.026),(0,0,-sign),
                            .004,.0167,r2=.0127,m=20,on=o))


def pin(o):
    r.body(o)
    breaks(o, [(.0015, lambda a,b: abs(a.z-b.z) < .00001 and (a-b).length > .007),
               (.002, lambda a,b: abs(a.z-b.z) < .00001 and a.z > 16.140)])
    r.holes(o)


def standoff(o):
    part = r.parts[o.name]
    _,start,axis,_,_ = D.solids(part.piece)[0][0]
    profile = [(0,.0061),(0,.0115),(.0015,.013),(.0201,.013),
               (.0216,.0115),(.0216,.0061),(.0201,.0046),(.0015,.0046)]
    r.swap(o,part.face(build(('turn',start,axis,profile,14),part.home)))


r.shape(311,mask)
r.shape(312,fork)
r.shape(314,standoff)
r.shape(315,pin)
r.as_drawn(314,'plain sleeve')
r.as_drawn(315,'turned pin')
r.shape(313,cheek)
r.plain(313,'calm cheek','+Y')
r.plain(311,'dark calm planes','+Y -Y +X -X -Z')
r.finish(grow={'HD-311': .032})
