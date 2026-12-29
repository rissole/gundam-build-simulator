import importlib.util, sys
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("rig_kit", HERE.parent/"rig-kit"/"build.py")
kit = importlib.util.module_from_spec(spec); spec.loader.exec_module(kit)
Part, obj, V, rot, move = kit.Part, kit.obj, kit.V, kit.rot, kit.move
kit.OUT = HERE/"output"
kit.PALETTE["slate"] = ("5d6a78",) + kit.PALETTE["slate"][1:]
kit.PALETTE.update(worn=("6f777d", .8, .45, 0), marking=("9c701d", .05, .5, 0), stripe=("222526", .05, .5, 0))

from math import cos, sin, tau
from mathutils.geometry import tessellate_polygon

# All shop dimensions below in mm.
S, D, W = 'slate', 'deep_slate', 'worn'
Y = (0,1,0)
beams = (-2265,-1195,-15,1190,2265)


def mm(*coords):
    return V(*(v*.001 for v in coords))


def section(p, paint, profile, axis, a, b):
    p.prism(paint, [(u*.001,v*.001) for u,v in profile], axis, a*.001, b*.001)


def clipped(x, z, c):
    return [(-x+c,-z),(x-c,-z),(x,-z+c),(x,z-c),
            (x-c,z),(-x+c,z),(-x,z-c),(-x,-z+c)]


def casting(p, paint, levels):
    p.loft([[mm(u,y,v) for u,v in clipped(x,z,c)] for y,x,z,c in levels], paint)


def bolt(p, base, axis, r, h, stud=False):
    b = mm(*base)
    n = V(*axis)
    t = h*.00025
    p.lathe(W, b, axis, [(-.001,r*.00136),(t,r*.00136)], 10, False)
    p.bolt(b+n*t, axis, r*.001, h*.001-t)
    if stud:
        p.lathe('steel', b, axis, [(h*.001-.001,r*.00058),
                                  (h*.001+.006,r*.00058)], 6, False)


def frame(p):
    p.span(D, mm(-2365,90,-480), mm(2365,100,480))
    rail = [(460,0),(557,0),(560,3),(560,15),(557,18),(504,18),
            (496,26),(496,80),(556,80),(560,84),(560,96),(556,100),(460,100)]
    for side in (-1,1):
        section(p,D,[(side*z,y) for z,y in rail], 'x',-2276,2276)
        section(p,D,[(side*x,y) for x,y in
                     [(2265,0),(2361,0),(2365,4),(2365,16),(2350,22),
                      (2350,78),(2365,84),(2365,96),(2361,100),(2265,100)]],
                'z',-481,481)
        for end in (-1,1):
            with p.frame(move(end*2.32,0,side*.516)):
                section(p,D,clipped(45,44,5),'y',0,100)
        for x in (-1760,-605,585,1770):
            with p.frame(move(x*.001,0,side*.528)):
                section(p,D,[(-68,17),(68,17),(58,29),(-58,29)],'z',-31,31)
                bolt(p,(0,29,0),Y,18,22,True)


def supports(p):
    half = [(40,100),(40,112),(36,116),(10,116),(10,244),(36,244),(40,248),(40,260)]
    for x in beams:
        with p.frame(move(x*.001,0,0)):
            section(p,S,half+[(-u,v) for u,v in reversed(half)],'z',-520,520)
            for side in (-1,1):
                with p.frame(move(0,.18,side*.526)):
                    section(p,S,clipped(43,79,7),'z',-7,7)
                    for y in (-44,44):
                        bolt(p,(0,y,side*7),(0,0,side),15,14)
                for sign in (-1,1):
                    reach = 92 if abs(x)>2200 and x*sign>0 else 158
                    section(p,S,[(sign*u,y) for u,y in
                                 [(9,99),(reach,99),(reach,109),(9,238)]],
                            'z',side*474-7,side*474+7)


def slot(p, name):
    if name not in p.slots:
        p.slots.append(name)
    return p.slots.index(name)


def sockets(p, face, xs, z):
    # Replace the land with a drilled face. Each counterbore has a flush
    # steel rim and a dark six-sided socket, all sharing the plate mesh.
    bm = p.bm
    loops = [list(face.verts)]
    if face.normal.z < 0:
        loops[0].reverse()
    bm.faces.remove(face)
    for x in xs:
        def circle(n,r,h):
            return [bm.verts.new(kit.xyz(mm(x+r*cos(tau*i/n),h,z+r*sin(tau*i/n))))
                    for i in range(n)]
        rim = circle(10,10,300)
        loops.append(rim)
        inner = circle(6,5,300)
        bottom = circle(6,5,295)
        for tri in tessellate_polygon([[v.co for v in ring] for ring in (rim,inner[::-1])]):
            bm.faces.new([(rim+inner[::-1])[i] for i in tri]).material_index = slot(p,'steel')
        for i in range(6):
            bm.faces.new((inner[i-1],inner[i],bottom[i],bottom[i-1])).material_index = slot(p,'graphite')
        bm.faces.new(bottom).material_index = slot(p,'graphite')
    vertices = sum(loops,[])
    for tri in tessellate_polygon([[v.co for v in ring] for ring in loops]):
        bm.faces.new([vertices[i] for i in tri]).material_index = slot(p,S)


def deck(p):
    edge = [(-556,260),(-560,264),(-560,268),(-548,268),(-548,289),
            (-560,289),(-560,296),(-556,300)]
    outline = edge[:]
    for z in (-270,0,270):
        outline.extend((z+u,y) for u,y in
                       [(-9,300),(-7,298),(-7,288),(-10,288),(-10,277),
                        (10,277),(10,288),(7,288),(7,298),(9,300)])
    outline += [(-z,y) for z,y in reversed(edge)]
    for a,b,xs in [(-2364.7,-1196,[-2265,-1215]),(-1194,1189,[-1175,-15,1170]),
                   (1191,2364.7,[1210,2265])]:
        start = len(p.bm.faces)
        section(p,S,outline,'x',a,b)
        p.bm.faces.ensure_lookup_table()
        faces = list(p.bm.faces)[start:]
        for i,f in enumerate(faces[:len(outline)]):
            (z,y),(zz,yy) = outline[i-1],outline[i]
            if abs(z-zz)>200 and y==yy==300 and abs(z+zz)>600:
                f.normal_update()
                sockets(p,f,xs,405 if z>0 else -405)
            elif max(abs(z),abs(zz))<300 and abs(z-zz)<=20:
                f.material_index = slot(p,W if min(y,yy)>277 else 'graphite')
            elif abs(z)==abs(zz)==548:
                f.material_index = slot(p,D)
            elif min(y,yy)==296 and max(y,yy)==300:
                # Split only the chamfer at irregular wear boundaries.
                current = f
                for frac in ([.19,.24,.29,.51,.78,.91] if a<0 else [.09,.48,.53,.94]):
                    cut = (a+(b-a)*frac)*.001
                    verts = []
                    for e in list(current.edges):
                        l,r = sorted(e.verts,key=lambda v:v.co.x)
                        if l.co.x < cut < r.co.x:
                            verts.append(kit.bmesh.utils.edge_split(e,l,(cut-l.co.x)/(r.co.x-l.co.x))[1])
                    other,_ = kit.bmesh.utils.face_split(current,*verts)
                    left,current = sorted((current,other),key=lambda g:g.calc_center_median().x)
                    left.material_index = slot(p,W if frac in (.19,.29,.78,.09,.53) else S)
                current.material_index = slot(p,W)
    for side in (-1,1):
        for x in (-1750,-605,585,1760):
            bolt(p,(x,278.5,548*side),(0,0,side),7,7)
        for sign in (-1,1):
            for j in range(6):
                z = 341+j*30
                section(p,'marking' if j%2 else 'stripe',
                        [(sign*(z+u),y) for u,y in [(0,262),(30,262),(54,298),(24,298)]],
                        'x',side*2364.5-.5,side*2364.5+.5)


def tie(p):
    with p.frame(move(.825,0,0)):
        half = [(67,0),(70,3),(70,14),(36,14),(36,85),(70,85),(70,97),(67,100)]
        section(p,D,half+[(-x,y) for x,y in reversed(half)],'z',573,1837)
        for z in (568,1843):
            with p.frame(move(0,.050,z*.001)):
                section(p,S,clipped(90,50,4),'z',-8,7)
                for x in (-61,61):
                    bolt(p,(x,0,7 if z==568 else -8),(0,0,1 if z==568 else -1),13,13)
        with p.frame(move(0,0,1.205)):
            section(p,S,clipped(90,103,5),'y',0,22)
            for x in (-63,63):
                bolt(p,(x,22,0),Y,16,21,True)


def stool(p):
    casting(p,D,[(0,75,55,8),(12,75,55,8)])
    for x in (-60,60):
        for z in (-40,40):
            bolt(p,(x,12,z),Y,9,10)
    casting(p,'yellow',[(11,61,40,26),(86,61,27,12),(105,61,38,13)])
    casting(p,'steel',[(104,62,40,10),(122,62,40,10)])
    casting(p,'rubber',[(121,58,36,9),(136,58,36,9),(140,54,32,7)])
    section(p,'steel',[(-67,55),(-60,55),(-60,148),(-66,154),(-74,154),(-67,100)],
            'z',-26,26)
    # Recessed fasteners driven from the exposed face below the pad.
    for z in (-13,13):
        bolt(p,(-67,84,z),(-1,0,0),7,6)


kit.reset()
bed = Part()
frame(bed)
supports(bed)
deck(bed)
obj('Bed',bed)
link = Part()
tie(link)
obj('Tie',link)
kit.bpy.context.view_layer.update()
kit.export('chamber_bed')
kit.reset()
support = Part()
stool(support)
obj('Stool',support)
kit.bpy.context.view_layer.update()
kit.export('bed_stool')
