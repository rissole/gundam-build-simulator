exec(open('models/leg-3d03/src/base.py').read())
s=loft([(z,rect(-x,x,y,Y,c)) for z,x,y,Y,c in [
(5950,210,-249,249,45),(6140,210,-249,249,45),(6170,390,-336,293,63),(6200,390,-336,293,63),(7080,390,-336,293,63),(7140,390,-336,293,63),(7180,300,-289,245,55),(7250,216,-152,170,32),(7640,216,-152,170,32),(7720,280,-300,141,45),(8110,280,-300,141,45),(8160,229,-231,141,32)]],bev=9)
def add(q):op(s,q)
def cut(q):op(s,q,True)
add(box(-340,340,-300,300,5920.5,5960,48,steel=1,bev=4))
add(extr([(z,x) for x,z in [(-330,5950),(330,5958),(400,6140),(360,6210),(-360,6210),(-400,6140)]],-90,90,1,bev=8))
# Front datum, recessed magnet window and spine
add(box(-143,143,270,310,6200,7120,14,bev=5))
add(box(-160,160,266,325,6180,7140,21,bev=8))
cut(box(-100,100,310,350,6480,6700,bev=4))
add(extr([(100,7050),(302,7080),(302,7130),(230,7170),(230,7600),(138,7790),(90,7790)],-120,120,0,bev=9))
for h in [-1,1]:
 for z in (6225,6395,6525,6660,6840,7050):
  add(cyl(1,z,h*129,18,319,333,steel=1,bev=3))
  cut(cyl(1,z,h*129,8,328,340,6))
holes=[];lands=[]
def pad(a,t,u,U,v,V,depth,flare=12,c=6):
 sg=copysign(1,t)
 add(loft([(t-sg*depth,rect(u-flare,U+flare,v-flare,V+flare,c+flare)),(t,rect(u,U,v,V,c))],a,steel=1,bev=3))
 lands.append((a,t,u+24,v+24))
def drill(a,t,u,v,r=12.25,d=50):
 k=copysign(1,t)
 cut(cyl(a,u,v,r,t+k*3,t-k*d))
 holes.append((a,t,u,v,r))
def boss(a,t,u,v):
 k=copysign(1,t)
 add(loft([(t-k*35,ring(u,v,28)),(t-k*6,ring(u,v,21)),(t,ring(u,v,21))],a,steel=1,bev=2))
 lands.append((a,t,u+12,v))
 drill(a,t,u,v,6.25,30)
for h in [-1,1]:
 for y in [-200,200]:drill(2,5960,h*250,y,13,45)
 pad(1,314.5,6190,7030,*sorted([320*h,420*h]),66,15,11)
 pad(0,h*419.5,-265,-165,6730,6990,58)
 pad(1,-404.5,6625,6885,*sorted([375*h,455*h]),107,25,9)
 pad(0,420,-300,-50,6240,6580,60) if h==1 else pad(0,-420,-300,-50,6240,6580,60)
 pad(1,-360,6240,6580,*sorted([130*h,420*h]),65)
 for z in (6233,6407,6813,6987):drill(1,314.5,z,370*h)
 for z in (6771,6945):drill(0,419.5*h,-215,z)
 for z in (6668,6842):drill(1,-404.5,z,416*h)
 pad(0,h*235,-95,135,7250,7600,43,9)
 add(box(*sorted([230*h,255*h]),-60,100,7395,7455,steel=1,bev=3))
 for z in (7310,7540):drill(0,h*235,35 if h<0 else -45,z,d=60)
 for x,z in [(110,6790),(110,6990),(60,6180),(60,6660),(60,7120)]:boss(1,-360,z,h*x)
 # Cast-in inspection recesses
 for y,Y,z,Z in [(12,203,6270,6665),(-95,192,6720,6960)]:
  cut(extr(rect(y,Y,z,Z,38),h*350,h*410,0,bev=9))
for x in (170,290):boss(1,-360,7130,x)
for y in (-20,80):boss(0,300,y,7900)
for y in (110,230):boss(0,420,y,7050)
for x in (150,210):
 for z in (7750,8050):boss(1,160,z,x)
pad(1,-172,7250,7600,-150,90,45,9)
add(box(-110,50,-192,-165,7395,7455,steel=1,bev=3))
for z in (7310,7540):drill(1,-172,z,50,d=60)
add(extr([(85,8000),(150,8000),(461,8050),(461,8230),(266,8180),(175,8150),(85,8140)],-200,40,0,bev=9))
add(box(-230,70,440,490,8030,8350,6,steel=1,bev=5))
lands.extend([(2,5960,280,150),(1,310,6590,0)])
lands.append((1,490,8190,-80))
for x in (-205,45):
 for z in (8055,8325):drill(1,490,z,x)
add(loft([(z,ring(0,0,r,64)) for z,r in [(8120,198),(8160,192),(8180,150),(8830,150)]]))
for h in [-1,1]:cut(box(*sorted([138*h,170*h]),-40,40,8340,8420))
bpy.ops.mesh.primitive_uv_sphere_add(segments=80,ring_count=48,radius=.45,location=(0,0,9.2))
ball=bpy.context.object
for mat in ['K.Frame','K.Steel']:ball.data.materials.append(b.materials[mat])
for f in ball.data.polygons:f.material_index=1
add(ball)
done(s,'LG-120-L',1,'Spar with integral hip neck and ball',[0,0,1],'LG-110-L__001')
exec(open(D+'/src/connected.py').read())
exec(open(D+'/src/measure.py').read())
save()
