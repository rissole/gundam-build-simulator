exec(open('models/leg-3d03/src/reload.py').read())
for old in list(fit.objects):b.objects.remove(old,do_unlink=True)
parts=[];bolts=[];washers=[]
def hardware(owner,i,p,d,neck=False):
 for washer in [False,True]:
  family='W-24' if washer else 'H-24070' if neck else 'LG-H24100'
  desc=('M24 washer' if washer else 'M24x70 bolt' if neck else 'M24x100 lug carrier bolt')
  if neck:desc+=' (neck collar clamp)'
  elif washer:desc+=' (lug carriers)'
  obj=b.objects.new('new',b.objects[family+('__025' if washer else '__001')].data)
  (washers if washer else bolts).append(obj)
  obj.location=Vector(p)*.001;obj.rotation_euler=Vector((0,0,1)).rotation_difference(Vector(d)).to_euler()
  done(obj,family,i+(76 if neck else 80) if washer else i+(20 if neck else 4),desc,d,owner.name,True)
  obj['seat']=list(obj.location);obj['axis']=d
def join(q):op(o,q)
def carve(q):op(o,q,True)
def crown(x,y):
 # Bore, both crown radii and the relief cone between them.
 def wall(c,n):
  r=hypot(c.x-x,c.z-7400);k=abs(c.y-y)
  return r<33 and abs(n.y)<.2 or c.z>7400 and r<53 and (abs(n.y)<.2 or 69<k<81)
 return wall
def barrel(c,n):
 # Band, sleeve and bore walls; r is measured at facet centres.
 r=hypot(c.x,c.y)
 return abs(n.z)<.2 and abs(n.x*c.x+n.y*c.y)>.99*r and min(abs(r-t) for t in (189,160,150))<1.5
# Forgings in world coordinates. Each cheek has a relieved, flared crown.
def clip(p,edge):
 # Convex plan p kept inside a convex outline.
 def order(p):
  c=sum((Vector(t) for t in p),Vector((0,0)))/len(p)
  return sorted(p,key=lambda t:atan2(t[1]-c.y,t[0]-c.x))
 p=order(p);edge=order(edge)
 for (u,v),(U,W) in zip(edge,edge[1:]+edge[:1]):
  d=lambda t:(U-u)*(t[1]-v)-(W-v)*(t[0]-u)
  out=[]
  for m,n in zip(p,p[1:]+p[:1]):
   a,c=d(m),d(n)
   if a>=0:out.append(m)
   if a*c<0:out.append(tuple(i+(j-i)*a/(a-c) for i,j in zip(m,n)))
  p=out
 return p
def hull(v):
 bm=bmesh.new()
 for p in v:bm.verts.new(p)
 bmesh.ops.convex_hull(bm,input=list(bm.verts))
 bmesh.ops.delete(bm,geom=[w for w in bm.verts if not w.link_faces],context='VERTS')
 bmesh.ops.dissolve_limit(bm,angle_limit=.001,verts=list(bm.verts),edges=list(bm.edges))
 bm.verts.index_update()
 r=[tuple(w.co) for w in bm.verts],[[w.index for w in f.verts] for f in bm.faces];bm.free()
 return raw(*r)
def cheek(x,y,h,arm):
 def profile(r,l):
  return [(7400+l*sin(i*pi/12),x+l*cos(i*pi/12)) for i in range(12,25)]+[(7400+r*sin(i*pi/12),x+r*cos(i*pi/12)) for i in range(13)]
 q=loft([(y+h*k,profile(r,l)) for k,r,l in ((47,39,82),(50,42,85),(70,42,85),(80,52,85),(94,52,85),(97,49,82))],1)
 # Straight cheek down to the arm, closing onto the arm's outline at its foot.
 lo,hi=sorted([y+h*47,y+h*97])
 top=rect(x-85,x+85,lo,hi,3)
 op(q,hull([(u,v,z) for z in (7324,7400) for u,v in top]+[(u,v,7298) for u,v in clip(top,arm)]))
 op(q,loft([(y+h*k,ring(7400,x,r)) for k,r in ((46,34),(49,31),(95,31),(98,34))],1),True)
 join(q)
for i,(x,y,h,u,title) in enumerate([(-339,339,-1,35,'outer front'),(464,124,1,-45,'inner front'),(-124,-464,-1,50,'inner rear')]):
 rear=i==2
 a=1 if rear else 0
 d=[0,h,0] if rear else [h,0,0]
 t=218 if rear else 281
 o=extr(rect(7251,7599,-150,90,15) if rear else rect(-95,135,7251,7599,15),h*(t-46),h*t,a,bev=4)
 if rear:
  arm=rect(-200.5,6.5,-559.5,-201.5,29)
  join(box(-201,7,-560,-201,7255,7310,29,bev=6))
  join(extr([(-206,7258),(-283,7260),(-218,7450),(-206,7450)],-150,-116,0,bev=4))
  carve(box(-111,51,-193,-160,7394,7456))
 else:
  if i==0:
   arm=rect(-414.5,-247.5,81.5,434.5,26)
   join(box(-415,-247,81,435,7255,7310,26,bev=6))
   edge=101
  else:
   arm=rect(253.5,541.5,.5,220.5,26)
   join(box(253,542,0,221,7255,7310,26,bev=6))
   edge=101
  join(extr([(z,h*w) for w,z in [(270,7258),(346,7260),(281,7450),(270,7450)]],edge,edge+34,1,bev=4))
  carve(box(*sorted([h*222,h*256]),-61,101,7394,7456))
 for k in [-1,1]:cheek(x,y,k,arm)
 hs=[]
 for z in (7310,7540):
  U,V=(z,u) if rear else (u,z)
  carve(cyl(a,U,V,13,h*(t-50),h*(t+5)))
  hs.append((a,h*t,U,V,13))
 done(o,'LG-%d-L'%(240+2*i),1,'Hip cylinder lug carrier '+title,d,s.name,wall=crown(x,y))
 connected(o);parts.append(o);check(o,hs,[])
 for j,z in enumerate((7310,7540)):hardware(o,2*i+j+1,(u,-t,z) if rear else (h*t,u,z),d)
# Split band and sleeve. Machine bore after fusing the clamp ears.
o=cyl(2,0,0,189,8190,8295,64,bev=4)
join(cyl(2,0,0,160,8288,8480,64,bev=3))
join(box(154,217,-30,30,8440,8480,5,bev=3))
join(box(-10,31,154,211,8190,8295,3,bev=3))
join(box(-10,54,-207,-152,8190,8295,5,bev=3))
carve(box(31,240,162,236,8180,8300))
carve(cyl(2,0,0,150.08,8180,8500,64))
carve(box(-230,1,-230,230,8180,8500))
join(box(138.3,155,-39.6,39.6,8340.4,8419.6,2,bev=2))
hs=[]
for z in (8217,8269):
 carve(cyl(0,186,z,13,-4,36));hs.append((0,31,186,z,13))
 carve(cyl(0,-186,z,12.25,-4,46));hs.append((0,1,-186,z,12.25))
for i,h in enumerate([1,-1]):
 if i:
  o=b.objects.new('half',o.data);spar.objects.link(o);o.rotation_euler.z=pi
 d=[h,0,0]
 done(o,'LG-125',i+1,'Neck collar half with stop tongue',d,s.name,wall=barrel)
 connected(o);parts.append(o)
 if not i:check(o,hs,[])
 for j,z in enumerate((8217,8269)):hardware(o,2*i+j+1,(31*h,186*h,z),d,True)
for obj in parts:fit.objects.unlink(obj)
for obj in bolts+washers+parts:fit.objects.link(obj)
save()
