"""09Lb. Run on the saved 09La scene. Form in mm, then convert once."""
import ast, sys, csv, math
from math import sin,cos,pi
from pathlib import Path
import bpy,bmesh
from mathutils import Matrix,Vector
root=Path.cwd()
dest=root/'models/foot-fa02'
sys.path.insert(0,str(root/'models/kit/src'))
from finish import finish

scene=bpy.context.scene
bpy.context.view_layer.layer_collection.children["context"].exclude=False
bpy.context.view_layer.update()
bpy.context.preferences.filepaths.save_version=0
# Use only the tooling functions from 09La. Its scene setup and builds are top-level.
base=dest/'src/soles_shells.py'
down=(0,0,-1)
lib=ast.parse(base.read_text())
lib.body=[n for n in lib.body if isinstance(n,ast.FunctionDef) and n.name in
    'group activate apply cleanup raw loft cham plane prism block roundtool cyl boolean add edge join paint ready metres part mount armor'.split()]
exec(compile(lib,str(base),'exec'))
shells=bpy.data.collections['shells']
context=bpy.data.collections['context']
assert 'toe-cap' not in bpy.data.collections
groups={g:group(g,shells) for g in ('toe-cap','inner-guard','outer-guard')}
calf=group('lg01_calf',context)
with bpy.data.libraries.load(str(root/'models/leg-lg01/output/leg-lg01.blend')) as (src,to):
    to.objects=[n for n in src.objects if n.startswith(('LG-100.','LG-400','LG-410','LG-415'))]
for obj in to.objects:
    calf.objects.link(obj)
    for slot in obj.material_slots:
        if slot.material and slot.material.name[:-4] in bpy.data.materials and slot.material.name.endswith('.001'):
            slot.material=bpy.data.materials[slot.material.name[:-4]]
assert len(calf.objects)==4
temp=group('tooling')
rows=list(csv.DictReader(open(root/'design/legs/foot-and-ankle/foot-components.csv')))
bmats=('Ivory','Frame','Rubber','Gap','Ochre','Red','Steel','Grey')
mats={s:bpy.data.materials['K.'+s] for s in bmats}
collar=bpy.data.objects['FA-405__001'].data
hardware={p:bpy.data.objects[p+'__5001'].data for p in ('S-12050','W-12')}
up=(0,0,1)

def seat(o,x,y,h,low=False):
    # LG-01 receivers end at h-46. Washer bears on h-16.
    def profile(p,mat='Ivory',n=24):
        return roundtool(x,y,[(h+z,r) for z,r in p],n,mat)
    boss=profile([(-46,31),(-43,34),(-11,34)])
    if low:boolean(boss,block(x-45,x+45,y-50,y-21,h-50,h,'Ivory'))
    add(o,boss)
    boolean(o,profile([(-49,11.3),(-40.9,11.3),(-40.9,6.6),(-15,6.6)],'Gap'))
    boolean(o,profile([(-16,15),(-14,17),(-4,17),(0,20),(9,26)],'Gap'))
    # Deep, flat-bottomed socket with a hexagonal entry chamfer.
    boolean(o,profile([(-6,18.8),(-2,22),(6,25)],'Gap',6))

def roof(y):return 600-(y-1500)*80/900
def section(y,h,x,z,b):
    return [(-x,y,b),(-x,y,h-z),(-610,y,h),(610,y,h),(x,y,h-z),(x,y,b)]
def blank(inside):
    # Parallel faces, with the break line moved in by the normal offset.
    d=20 if inside else 0
    def rib(y,h):
        w=730-34*max(0,min(1,(y-2040)/300))
        return section(y,h,w-d,(w-610-d)*.75+(5 if inside else 0),175 if inside else 200)
    return loft([rib(1490 if inside else 1500,roof(1490 if inside else 1500)-d*1.004),
                 rib(2040,roof(2040)-d*1.004),rib(2340,roof(2340)-d*1.004),
                 rib(2387.1 if inside else 2400,501.08 if inside else 520),
                 rib(2460-d,395.28 if inside else 400)],'Ivory')
o=blank(False)
boolean(o,blank(True))
for s in (-1,1):
    # Trim outside and close across the cut using the intersection of a sliver
    # with the roof blank. Rear remains open for the hinge.
    boolean(o,prism([(s*575,1500),(s*760,1685),(s*760,1440),(s*575,1440)],160,660,'Ivory'))
    a=blank(False)
    boolean(a,prism([(s*600,2510),(s*760,2350),(s*760,2321.6),(s*600,2481.6)],180,630,'Ivory'),'INTERSECT')
    add(o,a)
    boolean(o,prism([(s*595,2515),(s*760,2350),(s*760,2560),(s*595,2560)],150,630,'Ivory'))
    # Forward locator continues up into the sloping shoulder.
    footprint=cham(*sorted((s*664,s*696)),1842,1858,1)
    tab=loft([[(x,y,452.889) for x,y in footprint],
              [(x,y,roof(y)-.75*(abs(x)-610)-10) for x,y in footprint]],'Ivory')
    add(o,edge(tab,.65))
    boolean(o,prism([(1650,230),(1676,230),(1760,430),(1734,430)],*sorted((s*726,s*746)),'Gap',2))
# Hinge lever access. 30 mm on three sides of the swept clevis.
boolean(o,block(-94,94,1440,1576,490,635,'Ivory',18))
edge(o,3)
points=[(x,y,roof(y)) for y in (1630,2310) for x in (-560,560)]
for x,y,h in points:seat(o,x,y,h)
# Recess a narrow break across the roof and its folded shoulders.
tool=blank(False)
tool.data.transform(Matrix.Translation((0,0,-4)))
groove=block(-750,750,2207,2232,430,650,'Gap')
boolean(groove,tool)
boolean(o,groove)
bm=bmesh.new()
bm.from_mesh(o.data)
bmesh.ops.bisect_plane(bm,geom=list(bm.verts)+list(bm.edges)+list(bm.faces),dist=.0001,plane_co=(0,2232,0),plane_no=(0,1,0))
bm.to_mesh(o.data)
bm.free()
o.data.update()
for f in o.data.polygons:
    x,y,z=f.center
    if y>2231.99 and f.material_index==0 and (f.normal.z>.1 or f.normal.y>.3 or f.normal.x*x>300):
        f.material_index=bmats.index('Ochre')
external=[p for p in o.data.polygons if p.normal.z>.1 or p.normal.y>.3 or p.normal.x*p.center.x>300]
print('Band / exterior face area %.2f%%'%(100*sum(p.area for p in external if p.material_index==4)/sum(p.area for p in external)))
armor('FA-400','toe-cap',o,[(x,y,h-4) for x,y,h in points],up,9)
for obj in groups['toe-cap'].objects:obj['motion_group']='forefoot'

for s,g,pid,start in [(1,'inner-guard','FA-403-L',13),(-1,'outer-guard','FA-404-L',17)]:
    # Form in Y,Z,|X|. Step over the plate skirt behind its rear corner.
    path=[(-730,700),(-630,600),(-550,600),(-513,637),(-513,699),
          (840,699),(950,809),(940,970),(803,1150),(557,1490),(160,1600),
          (-160,1600),(-555,1490),(-636,1210),(-730,1020)]
    o=prism(path,710,730,'Ivory')
    # Tapered, open-ended flanges behind the leading and trailing facets.
    # Each cheek returns inwards on the forward edge only. The pitched
    # gasket passes behind the lower facet and the calf behind the upper.
    # Open fork at the top of the front return. Its inner branch
    # shields the piston from the front, with a clear central throat.
    ribs=[(920,808,403),(929,873,346),(919,965,311),(785,1143,311)]
    lip=loft([[(y,z,x),(y+20,z,x),(y+20,z,715),(y,z,715)] for y,z,x in ribs],'Ivory')
    add(o,lip)
    blade=[(796,1128,311,535),(716,1253,311,516),(658,1370,323,475),
           (636,1468,348,449),(635,1485,365,432)]
    add(o,loft([[(y,z,x),(y+20,z,x),(y+20,z,X),(y,z,X)] for y,z,x,X in blade],'Ivory'))
    # A short folded aft hem stiffens the free edge clear of the lug.
    add(o,prism([(-727,803),(-707,803),(-707,1015),(-642,1149),
                 (-661,1155),(-727,1020)],668,714,'Ivory'))
    boolean(o,prism(cham(-200,200,820,1180,60),535,754,'Ivory'))
    # Window reveal, sloped outer arris and panel joints.
    boolean(o,loft([[(u,v,w) for u,v in cham(-200-d,200+d,820-d,1180+d,60+.586*d)] for w,d in [(721,0),(734,13)]],'Ivory'))
    for poly in [[(-666,1060),(-641,1060),(-516,1376),(-541,1376)],
                 [(228,1190),(252,1183),(332,1530),(308,1536)]]:
        boolean(o,prism(poly,726,740,'Gap'))
    if s<0:
        trim=[(366,810),(567,810),(636,941),(435,941)]
        boolean(o,prism(trim,722,738,'Gap'))
        lid=prism([(381,819),(561,819),(620,932),(440,932)],722.1,728,'Frame')
        for j in range(3):
            x=438+j*45
            boolean(lid,prism([(x,841),(x+21,841),(x+57,910),(x+36,910)],724,731,'Gap'))
        join(o,edge(lid,1.3))
    for y in (-650,790):
        add(o,edge(block(y-8,y+8,884,916,680,715,'Ivory',1),.8))
    edge(o,2.6)
    points=[(-600,720),(700,720),(-500,1450),(500,1450)]
    for y,z in points:seat(o,y,z,730,y==700)
    o.data.transform(Matrix(((0,0,s,0),(1,0,0,0),(0,1,0,0),(0,0,0,1))))
    armor(pid,g,o,[(s*726,y,z) for y,z in points],(s,0,0),start)
for g in groups.values():
    for obj in g.objects:
        if obj['part_id'] in ('W-12','FA-405'):obj['release_mm']=0.
# Relieve the existing plate locally for the swept roll clevis and pitch
# gasket. Retain the complete bearing faces, slots and attachment datums.
plate=bpy.data.objects['FA-401-L__001']
plate.data.transform(Matrix.Scale(1000,4))
boolean(plate,prism([(565,-510),(623,-510),(623,-275),(590,-232),(565,-232)],632,720,'Ivory'))
boolean(plate,prism([(-639,720),(-610,691),(-610,866),(-639,837)],630,723,'Ivory'))
boolean(plate,prism([(-468,734),(-439,760),(-439,830),(-468,850)],630,723,'Ivory'))
cleanup(plate)
plate.data.transform(Matrix.Scale(.001,4))
plate.data.update()
plate.data.set_sharp_from_angle(angle=math.radians(38))
for face in plate.data.polygons:face.use_smooth=True
m=plate.modifiers.new('Plane normals','WEIGHTED_NORMAL')
m.keep_sharp=True
m.weight=75
apply(plate,m)
bpy.data.collections.remove(temp)
for me in {o.data for o in shells.all_objects}:
    me.use_fake_user=False
    finish(me)
bpy.data.orphans_purge(do_recursive=True)
bpy.context.view_layer.update()
bpy.ops.wm.save_as_mainfile(filepath=str(dest/'foot-fa02.blend'),compress=True)
