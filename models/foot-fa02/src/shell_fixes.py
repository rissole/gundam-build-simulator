"""09Lc forming operations on the saved 09Lb shell meshes. Dies in mm."""
import ast, sys, math, bpy, bmesh
from math import sin,cos,pi
from mathutils import Vector, Matrix
from pathlib import Path
dest=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(dest.parent/'kit/src'))
from finish import finish
bpy.context.preferences.filepaths.save_version=0
shells=bpy.data.collections['shells']
temp=bpy.data.collections.new('09Lc tooling')
bpy.context.scene.collection.children.link(temp)
bmats=('Ivory','Frame','Rubber','Gap','Ochre','Red','Steel','Grey')
mats={s:bpy.data.materials['K.'+s] for s in bmats}
for source,names in [('soles_shells','activate apply cleanup raw loft cham plane prism block roundtool cyl boolean add edge join paint well'),('toe_guards','seat roof')]:
    path=dest/'src'/(source+'.py')
    lib=ast.parse(path.read_text())
    lib.body=[n for n in lib.body if isinstance(n,ast.FunctionDef) and n.name in names.split()]
    exec(compile(lib,str(path),'exec'))

def edit(pid):
    o=bpy.data.objects[pid+'__001']
    me=o.data
    me.transform(Matrix.Scale(1000,4))
    if me.has_custom_normals:
        activate(o)
        bpy.ops.mesh.customdata_custom_splitnormals_clear()
        o.select_set(False)
    idx=[bmats.index(me.materials[p.material_index].name[2:]) for p in me.polygons]
    me.materials.clear()
    for k in bmats:me.materials.append(mats[k])
    for p,i in zip(me.polygons,idx):p.material_index=i
    return o
def close(o):
    cleanup(o)
    o.data.transform(Matrix.Scale(.001,4))
    used={p.material_index for p in o.data.polygons}
    for i in reversed(range(len(bmats))):
        if i not in used:o.data.materials.pop(index=i)
    o.data.update()
def fold(o,cuts):
    bm=bmesh.new()
    bm.from_mesh(o.data)
    for axis,pos in cuts:
        n=Vector((0,0,0))
        n[axis]=1
        bmesh.ops.bisect_plane(bm,geom=[*bm.verts,*bm.edges,*bm.faces],dist=.0003,plane_co=n*pos,plane_no=n)
    bm.to_mesh(o.data)
    bm.free()
    o.data.update()
def unclip(o,test):
    # Remove the disconnected inset pieces from the existing skin.
    bm=bmesh.new()
    bm.from_mesh(o.data)
    left=set(bm.verts)
    while left:
        v=left.pop()
        island={v}
        stack=[v]
        while stack:
            v=stack.pop()
            for e in v.link_edges:
                w=e.other_vert(v)
                if w in left:
                    left.remove(w)
                    island.add(w)
                    stack.append(w)
        if test(island):bmesh.ops.delete(bm,geom=list(island),context='VERTS')
    bm.to_mesh(o.data)
    bm.free()
def span(s,a,b):return sorted((s*a,s*b))

# Roll the old diagonal impressions back out of the wings. Restripe the
# outside only, keeping the entire back of the presswork ivory.
o=edit('FA-402')
for s in [-1,1]:
    add(o,prism([(-766,233),(-719,233),(-582,492),(-632,492)],*span(s,721,730),'Ivory',2))
for p in o.data.polygons:
    if p.material_index==4 or abs(p.center.x)>710:p.material_index=0
fold(o,[(2,257)])
for p in o.data.polygons:
    x,y,z=p.center
    if z<257 and y<-810 and p.normal.y<-.4:p.material_index=4
# U open to the back with eased leading corners, above the red strip.
notch=[(-208,-930),(208,-930),(208,-850),(148,-790),(-148,-790),(-208,-850)]
boolean(o,edge(prism(notch,505,640,'Ivory'),3,seg=2))
close(o)

# Preserve the hub frame, its throat and both locating tabs. Form a folded
# rim around that central panel, using the original four seat profiles.
for s,pid in [(1,'FA-403-L'),(-1,'FA-404-L')]:
    o=edit(pid)
    tr=Matrix(((0,0,s,0),(1,0,0,0),(0,1,0,0),(0,0,0,1)))
    o.data.transform(tr.inverted())
    cleanup(o)
    unclip(o,lambda island:all(350<v.co.x<650 for v in island))
    boolean(o,block(-673,811,786,1300,672,750,'Ivory'),'INTERSECT')
    for lo,hi,b,t in [(-673,-466,1030,1300),(212,380,1150,1300),(340,666,794,974)]:
        add(o,block(lo,hi,b,t,718,730,'Ivory'))
    for p in o.data.polygons:
        if abs(p.center.x)>210:p.material_index=0
    # 7 silhouette facets plus the step over the rear end of the skirt.
    outside=[(-730,600),(843,600),(980,919),(542,1532),(146,1600),(-148,1600),(-676,1510)]
    inside=[(-653,600),(764,600),(894,912),(498,1469),(140,1532),(-144,1532),(-606,1453)]
    def loop(t,x):
        # Taper the free edge of the crown outboard of the swept shin.
        # The pad and all four mounting lands retain their original gauge.
        crown={698:720,718:726,697:719}
        return [(a+t*(c-a),b+t*(d-b),crown.get(x,x) if b>1400 else x)
                for (a,b),(c,d) in zip(outside,inside)]
    rim=loft([loop(0,698),loop(0,718),loop(1,730)],'Ivory')
    boolean(rim,loft([loop(.025,675),loop(.025,697),loop(1.05,710)],'Ivory'))
    # Trim off the inside web to leave the parallel, 20 mm face.

    boolean(rim,prism([(-550,563),(1050,563),(1050,699),(-513,699),(-513,637),(-550,600)],640,765,'Ivory'))
    boolean(rim,block(-669,807,790,1296,650,750,'Ivory'))
    add(o,rim)
    boolean(o,prism([(751,680),(1050,680),(1050,719),(798,706),(751,699)],640,750,"Ivory"))
    for y,z in [(-600,720),(700,720),(-500,1450),(500,1450)]:
        seat(o,y,z,730,y==700)
    for a,b in [((-630,824),(-586,1399)),((867,911),(551,1353))]:
        v=Vector(b)-Vector(a)
        n=Vector((-v.y,v.x)).normalized()*12.5
        def shoulder(h,d):
            m=n*(1-d/12.5)
            return [(u,v,h) for u,v in [Vector(a)-m,Vector(b)-m,Vector(b)+m,Vector(a)+m]]
        boolean(o,loft([shoulder(735,0),shoulder(730,0),shoulder(725,6)],'Ivory'))
        for face in o.data.polygons:
            if abs(face.center.z-725)<.001 and face.normal.z>.99:face.material_index=3
    for p in o.data.polygons:
        y,z,x=p.center
        if abs(y)<211 and abs(z-1000)<191 and (x<729.99 and x>710.01):p.material_index=3
    o.data.transform(tr)
    close(o)


# Stepped recess with a 92 x 460 mouth and a recessed, chamfered floor.
def slot(o,s,y,z,taper=False):
    def layer(inset,d):
        return [(s*(730-inset-(.1133333333*max(0,u-2040) if taper else 0)),u,v)
                for u,v in cham(y-230+d,y+230-d,z-46+d,z+46-d,23-d*.5)]
    tool=loft([layer(-6,0),layer(0,0),layer(5,6),layer(9,6),layer(11,9)],'Gap')
    if taper:
        # Follow the change in plan width at the toe's side break.
        for v in tool.data.vertices:v.co.x+=s*.1133333333*max(0,v.co.y-2040)
        fold(tool,[(1,2040)])
        for v in tool.data.vertices:v.co.x-=s*.1133333333*max(0,v.co.y-2040)
    boolean(o,tool)
    for p in o.data.polygons:
        x,u,v=p.center
        depth=730-abs(x)-(.1133333333*max(0,u-2040) if taper else 0)
        if abs(u-y)<231 and abs(v-z)<47 and .05<depth<5.01:p.material_index=0

o=edit('FA-400')
# Release relief around each locator. Clear the socket web below its rim.
for v in o.data.vertices:
    x,y,z=v.co
    if 663<abs(x)<697 and 1841<y<1859 and 451<z<535:
        v.co.x=math.copysign(680+(abs(x)-680)*.96,x)
        v.co.y=1850+(y-1850)*.92
        if z<455:v.co.z+=7.611
for s in [-1,1]:
    add(o,prism([(1639,218),(1684,218),(1777,443),(1726,443)],*span(s,720,730),'Ivory',2))
    slot(o,s,1936,315,True)
# Replace only the last fold ahead of the front pair of wells. The inner
# arris clears both the end plane and the diagonal rail corners.
boolean(o,block(-800,800,2352,2550,100,650,'Ivory'))
def nose(inner):
    w=676 if inner else 696
    def rib(y,h,k,d):
        b=167 if inner else 200
        return [(-w,y,b),(-w,y,h-d),(-k,y,h),(k,y,h),(w,y,h-d),(w,y,b)]
    if inner:
        arr=[rib(2348,roof(2348)-20.08,610,54.5),rib(2406,499.38,610,54.5),rib(2447,461,588,35)]
    else:
        arr=[rib(2349,roof(2349),610,64.5),rib(2416,roof(2416),610,64.5),rib(2460,470,588,43)]
    t=loft(arr,'Ivory' if inner else 'Ochre')
    limit=3101 if inner else 3121
    for s in [-1,1]:
        boolean(t,prism([(s*590,limit-590),(s*735,limit-735),(s*735,2580),(s*590,2580)],140,610,'Ivory' if inner else 'Ochre'))
    return t
front=nose(False)
boolean(front,nose(True))
add(o,front)
# Centre ridge dies away at the well lands, preserving their seating planes.
fold(o,[(0,x) for x in (-480,0,480)])
for v in o.data.vertices:
    x,y,z=v.co
    if z>300:v.co.z+=24*max(0,1-abs(x)/480)
for p in o.data.polygons:
    x,y,z=p.center
    if y>2350:p.material_index=4 if p.normal.z>.12 or p.normal.y>.25 or p.normal.x*x>300 else 0
    if abs(x)>700 and y<1780 and p.material_index==3 and (z>363 or y<1705):p.material_index=0
close(o)

o=edit('FA-401-L')
unclip(o,lambda island:all(abs(v.co.x)>720 for v in island))
for s in [-1,1]:
    add(o,prism([(-298,505),(-131,505),(-54,636),(-223,636)],*span(s,721,730),'Ivory',2))
    slot(o,s,-80,572)
    # 25 mm scribe steps up at the leading end of the long skirt.
    poly=[(-419,487),(674,487),(754,550),(818,550),(818,575),(745,575),(665,512),(-419,512)]
    boolean(o,edge(prism(poly,*span(s,726,739),'Gap',2),1.6,seg=2))
# Retain the rear openings, actuator relief, slots, tab pair, and the
# unmodified guard interface. Re-form only the exposed shoulder.
for s in [-1,1]:
    boolean(o,block(*span(s,595,760),870,1240,400,750,'Ivory'))
    def section(y,drop,bottom):
        # Offset the lower skin across the bevel; roll the open skirt hem.
        t=drop/135
        below=20*math.sqrt(1+t*t)
        return [(s*x,y,z) for x,z in [(593,700),(595,700),(726,700-131*t),(730,696-drop),
            (730,bottom+6),(724,bottom),(714,bottom),(710,bottom+4),
            (710,700-115*t-below-4),(706,700-111*t-below),(595,680),(593,680)]]
    wing=loft([section(*row) for row in [(870,0,467),(941,36,275),(978,36,256),
                (1030,36,256),(1065,16,256),(1135,16,256),(1153,26,256),(1178,32,280),(1210,32,370)]],'Ivory')
    # Keep a full-height escape for the outboard jaw during the +Z pull.
    clearance=[(1064,180),(1136,180),(1136,651),(1126,662),(1074,662),(1064,651)]
    boolean(wing,prism(clearance,*span(s,688,755),'Ivory',2))
    add(o,wing)
    # Level land at the original well datum, flared into the pitched facet.
    add(o,roundtool(s*650,1060,[(671,45),(683,49),(699,36),(700,33)],32,'Ivory'))
    well(o,s*650,1060,700,0)
# Shallow central crest flanked by two valleys. Keep the rear throat straight.
fold(o,[(0,x) for x in (-437,-345,0,345,437)]+[(1,1154),(1,1198)])
def sink(x,y):
    return min(1,abs(x)/345,max(0,(437-abs(x))/92))*15+max(0,y-1154)*(.355+.52*min(1,max(0,(abs(x)-345)/92)))
for v in o.data.vertices:
    x,y,z=v.co
    if z>640 and y>520:
        if z<652 and 1140<y<1153 and 310<abs(x)<380:continue
        v.co.z-=sink(x,y)
o.data.update()
for s in [-1,1]:
    # Scored runs parallel to the roof crease with bevelled pocket lips.
    die=loft([[(s*x,y,700-sink(x,y)+h) for x,y in cham(321+d,346-d,586+d,1140-d,8-d*.5)] for h,d in [(8,0),(0,0),(-3,3),(-5,3)]],'Gap')
    boolean(o,die)
    # Burnish the roof scores and folded leading rim with an eased step.
    for p in o.data.polygons:
        x,y,z=p.center
        if 320<abs(x)<347 and 585<y<1141 and z>696-sink(x,y):p.material_index=0
# The nose return follows the crest on the underside, clear of the raised
# stop in the central span. Blend its edges into the existing folded skin.
def lip(x):
    z=700-sink(x,1210)
    return [(x,1210,z-14),(x,1210,z-32),(x,1207,z-35),(x,1195,z-35),
            (x,1191,z-31),(x,1191,z-25),(x,1199,z-22),(x,1199,z-10)]
for s in (-1,1):
    t=loft([lip(s*x) for x in (393,437,573,592)],'Ivory')
    add(o,edge(t,1.75,seg=3))
# Roll both shoulders of each recessed slot, retaining a dark floor.
for s in (-1,1):
    def bead(x,d):
        return [(s*x,u,v) for u,v in cham(-310+d,150-d,526+d,618-d,23-.5*d)]
    lipdie=loft([bead(723,5),bead(725,6),bead(726,8),bead(726,11),bead(724,14),bead(718,14)],'Frame')
    boolean(lipdie,loft([bead(710,13),bead(735,13)],'Frame'))
    add(o,lipdie)
close(o)

bpy.data.collections.remove(temp)
for obj in shells.all_objects:
    if obj['part_id'] in ('FA-300','FA-301','FA-400','FA-401-L','FA-402','FA-403-L','FA-404-L'):
        me=obj.data
        me.set_sharp_from_angle(angle=math.radians(26))
        for f in me.polygons:f.use_smooth=True
        m=obj.modifiers.new('Keep panel planes','WEIGHTED_NORMAL')
        m.keep_sharp=True
        m.weight=100
        apply(obj,m)
        # Lock broad planes even alongside a tiny triangulated boss fillet.
        me.update()
        normals=[v.vector.copy() for v in me.corner_normals]
        for p in me.polygons:
            if p.area>.0005 or max(abs(k) for k in p.normal)>.99999:
                for i in p.loop_indices:normals[i]=p.normal
        me.normals_split_custom_set(normals)
for me in {o.data for o in shells.all_objects}:finish(me)
bpy.data.orphans_purge(do_recursive=True)
bpy.context.view_layer.update()
bpy.ops.wm.save_as_mainfile(filepath=str(dest/'foot-fa02.blend'),compress=True,relative_remap=False)

