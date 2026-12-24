import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent))
sys.dont_write_bytecode=True
import build
from build import *
C=build.C=collection('stays',B.collections['shin'])
beam_id='LG-100-L__001'
def hardware(owner,i,pt,axis):
 for src,j,title in [('H-24090',21,'M24x90 bolt'),('W-24',53,'M24 washer')]:
  o=B.objects.new('part',B.objects[src+'__001'].data);C.objects.link(o)
  o.location=V(pt)*.001;o.rotation_euler=V((0,0,1)).rotation_difference(V(axis)).to_euler()
  meta(o,f'{src}__{i+j:03}',title+' (calf and shin stay feet)',axis,owner,pt)
def side():
 o=prism(1,-300,-205,[(640,2367),(740,2367),(740,2500),(786,2640),(786,4160),(640,4160)],7)
 add=lambda p:op(o,p)
 cut=lambda p:op(o,p,True)
 add(box(650,750,-854,77,2367,2487,8))
 add(box(650,815,-854,77,4030,4160,8))
 # Haunches on the forward side of the post, outside the holder corridor.
 add(prism(0,665,732,[(-218,2470),(-100,2470),(-100,2487),(-205,2590),(-218,2590)],5))
 add(prism(0,665,768,[(-218,3900),(-205,3900),(-100,4030),(-100,4045),(-218,4045)],5))
 add(box(450,496,-130,50,3340,3660,6))
 add(prism(2,3390,3610,[(476,-120),(642,-165),(665,-240),(747,-240),(747,-142),(620,-88),(476,-78)],7))
 for z,w in [(3160,810),(4010,800)]:
  add(box(700,795,-237,331,z+6,z+74,6))
  for direction in ([-1,1] if z==3160 else [-1]):
   h=z+40+direction*34
   add(prism(0,712,775,[(-220,h-12*direction),(-145,h-12*direction),
                         (-145,h),(-205,h+60*direction),(-220,h+60*direction)],5))
  add(prism(2,z,z+80,[(780,305),(w,305),(w,333.5),(w-5,338.5),(780,338.5)]))
 for z,Z in [(2610,3080),(3260,3730),(3790,3970)]:
  cut(box(752,820,-278,-227,z,Z,11))
 for z,X in [(2427,798),(4166,849.5)]:
  for y in [-810,35]:
   add(cyl(0,650,X,y,z,60,24,3))
   cut(cyl(0,630,865,y,z,18.5))
 for z in [3413,3587]:cut(cyl(0,440,520,-40,z,13,24))
 for p in o.data.polygons:
  x,y,z=p.center*1000
  if abs(y-338.5)<.01 or min(abs(x-t) for t in (798,849.5,496,450))<.01:p.material_index=1
 return o
def front():
 L=hypot(94,1960)/2
 o=prism(1,430,529,[(-55,-L+26),(55,-L+26),(75,-176),(75,176),
                     (55,L-26),(-55,L-26),(-75,176),(-75,-176)],8)
 add=lambda p:op(o,p)
 cut=lambda p:op(o,p,True)
 add(box(-75,75,430,535,-183,183,8))
 cut(box(-40,40,411,550,-150,150,6))
 add(box(-65,65,350,396,-174,174,6))
 for s in [-1,1]:
  add(mirror(box(45,65,386,441,-163,163,4),s))
  add(box(-61,61,380,457,s*161-11,s*161+11,4))
  add(cyl(1,429,543.55,0,s*L,60,24,3))
  cut(cyl(1,400,570,0,s*L,18.5))
  cut(cyl(1,340,407,0,s*hypot(87,4.2),13,24))
  cut(box(-30,30,503,550,565*s-300,565*s+300,13))
 for p in o.data.polygons:
  if min(abs(p.center.y*1000-t) for t in (350,396,543.55))<.01:p.material_index=1
 return move(o,Matrix.Translation((.369,0,3.225))@Matrix.Rotation(atan2(94,1960),4,'Y'))
for front_pair,make in enumerate((side,front)):
 base=make()
 for i,s in enumerate([-1,1]):
  if i:o=base
  else:
   o=base.copy();o.data=base.data.copy();C.objects.link(o)
   if front_pair:
    o.data=base.data;M=Matrix.Translation((-.369,0,3.225))@Matrix.Rotation(-2*atan2(94,1960),4,"Y")@Matrix.Translation((-.369,0,-3.225));o.matrix_world=M;bpy.context.view_layer.update()
   else:mirror(o,s)
  if front_pair:
   name=f'LG-480__00{i+1}';title='Shin front plate stay';axis=[0,1,0]
   feet=[(s*364.8,396,3138),(s*373.2,396,3312)]
   holes=[(1,543.55,s*x,z,18.5) for x,z in [(322,2245),(416,4205)]]+[(1,396,x,z,13) for x,y,z in feet]
   lands=[(1,350,s*369,3225),(1,396,s*369,3225)]
  else:
   name=['LG-482-L__001','LG-483-L__001'][i];title='Calf '+['outer','inner'][i]+' shell stay';axis=[s,0,0]
   feet=[(s*496,-40,z) for z in [3413,3587]]
   holes=[(0,s*x,y,z,18.5) for x,z in [(798,2427),(849.5,4166)] for y in [-810,35]]+[(0,s*496,y,z,13) for x,y,z in feet]
   lands=[(0,s*x,-40,3500) for x in [450,496]]+[(1,338.5,s*790,z) for z in [3200,4050]]
  meta(o,name,title,axis,beam_id);
  if not front_pair or i:done(o)
  measure(o,holes,lands)
  for k,pt in enumerate(feet):hardware(name,front_pair*4+i*2+k,pt,axis)
save()
