"""Arm-mast transport gear. Fabrication dimensions below are millimetres."""
import json, sys
from math import *
from pathlib import Path
from contextlib import contextmanager
from importlib.util import module_from_spec, spec_from_file_location
import bpy
from mathutils import Matrix, Vector as V

HERE = Path(__file__).resolve().parent
sys.dont_write_bytecode = True
spec = spec_from_file_location("rig_kit", HERE.parents[1]/"rig-kit/build.py")
kit = module_from_spec(spec)
spec.loader.exec_module(kit)
kit.OUT = HERE/"output"
MAST = kit.rot((1,0,0), -90)
at = lambda x,y,z: (x,z,-y)
SPEC = json.loads((HERE/"cart_spec.json").read_text())
Y,S,D,T,G,R,B,O = "yellow slate deep_slate steel graphite rubber bronze ochre".split()
X,A,Z = (1,0,0),(0,1,0),(0,0,1)

@contextmanager
def node(name):
    global p
    info = nodes[name]
    parent = info['parent']
    origin = V(info['at'])
    offset = origin - (V(nodes[parent]['at']) if parent else V())
    p = kit.Part()
    with p.frame(MAST @ Matrix.Translation(-origin) @ Matrix.Scale(.001,4)):
        yield
    objects[name] = kit.obj(name,p,at=at(*offset),parent=objects.get(parent))

def box(m,x,u,y,v,z,w,b=2):
    p.span(m,(min(x,u),y,z),(max(x,u),v,w),b*.001)

def plate(m,x,u,profile,b=2):
    p.prism(m,[(z,y) for y,z in profile],'x',min(x,u),max(x,u),b*.001)

def turn(m,c,d,profile,hole=0,n=16):
    if hole: p.ring_solid(m,c,d,profile,hole,n)
    else: p.lathe(m,c,d,profile,n)

def shaft(m,x,u,y,z,r,hole=0,n=16,b=0):
    l,h=sorted((x,u))
    profile=[(l,r-b),(l+b,r),(h-b,r),(h,r-b)] if b else [(l,r),(h,r)]
    turn(m,(0,y,z),X,profile,hole,n)

def stud(c,d=Z,r=9,h=6,m=T):
    p.hexa(m,c,d,r,h,1)

def window(i,y):
    for l,h,z,w in [(210,305,140,145),(210,305,195,220),(210,235,145,195),(285,305,145,195)]:
        box(S,i*l,i*h,y,y+10,z,w,0)

def trestles():
    for rear,name,y,a,b,h in [(True,'Rear',575,60,75,820),(False,'Foot',1515,55,25,720)]:
        with node(name+'_Trestle'):
            f=75 if rear else 45
            box(S,-300,300,y-f,y+f,220,241,4)
            box(D,-217,217,y-f+9,y+f-9,240,254,4)
            box(S,-100,100,y-f+10,y+f-10,253,262,2)
            mid=(270+h)/2
            box(S,-a+10,a-10,y-b,y-b+10,261,h-31)
            box(S,-a+10,a-10,y+b-10,y+b,261,h-31)
            box(Y,-a,a,y-b,y+b,h-32,h-16,3)
            box(R,-a+2,a-2,y-b+2,y+b-2,h-16,h,3)
            for i in [-1,1]:
                box(S,i*(a-19),i*(a-9),y-b+2,y+b-2,261,h-30)
                box(S,i*(a-11),i*a,y-b+9,y+b-9,mid-6,mid+6)
                for z in (mid-115,mid+54,mid+145):
                    shaft(T,i*(a-10),i*(a-6),y,z,6,0,12,1)
                for j in [-1,1]:
                    edge=y+j*b
                    box(S,i*(a-10),i*a,min(edge,edge-j*10),max(edge,edge-j*10),261,h-31,1)
                    stud((i*85,y+j*(55 if rear else 22),261),Z,9,9)
                    p.prism(D,[(i*(a-10),261),(i*(a-1),261),(i*(a-1),284),(i*(a-10),367)],
                            'y',y+j*(b-10)-5,y+j*(b-10)+5,.001)
                    stud((i*(a-5),y+j*(b-14),292),(i,0,0),7,5)
                turn(T,(i*257,y,240),Z,[(0,24),(4,24),(4,10),(18,10)])
                turn(G,(i*257,y,253),Z,[(0,13),(4,22),(12,22),(15,18)],0,12)
                box(G,i*257-32,i*257+32,y-8,y+8,256,270,3)
                if rear:
                    box(S,i*120,i*160,-426,501,220,260,4)
                    window(i,-426)
                    box(S,i*197,i*305,-421,-367,130,143)
                    box(S,i*197,i*305,-421,-367,209,220)
                    box(S,i*148,i*215,-425,-367,140,220)

            if rear:
                box(S,-200,200,-426,-367,130,220,5)

def dock():
    with node('Strips'):
        box(S,-200,200,-660,-580,20,30)
        for i in [-1,1]:
            box(S,i*340,i*540,1200,2100,0,18,0)
            plate(S,i*340,i*540,[(2097,0),(2250,0),(2250,3),(2097,18)],0)
            for a in [349,531]:
                box(Y,i*(a-6),i*(a+6),1208,2096,16,20,0)
                for y in [1240,1660,2060]:
                    turn(G,(i*(a+(21 if a==349 else -21)),y,17),Z,[(0,13),(2,11)],0,12)
                    stud((i*(a+(21 if a==349 else -21)),y,18),Z,7,2)
            box(S,i*200,i*330,-660,-500,20,35)
            for x in [215,312]:
                for y in [-635,-524]:
                    # Flush heads
                    stud((i*x,y,31),Z,10,3)
            for a in [225,282]:
                plate(D,i*(a+2),i*(a+11),[(-610,35),(-550,35),(-550,207),(-566,225),(-594,225),(-610,207)])
                shaft(T,i*a,i*(a+13),-580,198,14,0,12,1)
            box(S,i*208,i*229,-610,-399,170,210)
            box(R,i*209,i*230,-400,-376.8,171,209)
    for i,name in [(1,'R'),(-1,'L')]:
        with node('Hook_'+name):
            shaft(B,i*243,i*277,-580,198,18,8,16,1)
            plate(Y,i*242,i*278,[(-579,188),(-345,188),(-345,212),(-351,226),(-365,226),(-365,210),(-579,210)],1.6)

def catcher():
    with node('Catcher'):
        shaft(S,-250,-230,0,0,135,85,24,2)
        shaft(D,-1449,-1434,0,0,135,32,24,2)
        shaft(T,-1450,-1425,0,0,49,29,24,2)
        shaft(G,-1450,-255,0,0,29,23,24,1)
        shaft(B,-280,-256,0,0,30,23,16,1)
        for k in range(3):
            with p.frame(kit.rot(X,k*120)):
                shaft(T,-1435,-245,0,115,18,0,16,1)
                box(S,-1443,-1430,-10,10,41,120)
                stud((-1447,0,115),(-1,0,0),14,3,G)
                stud((-239,0,115),X,13,8,T)
        shaft(B,-1449,-1444,0,0,41,24,6)
    with node('Draw_Rod'):
        shaft(T,-1440,-330,0,0,22,0,24)
        def arc(r,a,b,n):
            return [(r*cos(a+(b-a)*j/n),r*sin(a+(b-a)*j/n)) for j in range(n+1)]
        # Half sections split through the slot centres, angle from +z toward +s.
        for sign in [1,-1]:
            for lo,hi,rad in [(40,60,0),(26,40,1),(0,26,2)]:
                outer=arc(22,0,pi,12)
                a=asin(4/13)
                if rad==0: inner=arc(13,0,pi,12)
                elif rad==2: inner=[(18,0),(18,4)]+arc(13,a,pi-a,14)+[(-18,4),(-18,0)]
                else:
                    inner=arc(18,0,pi/2+asin(4/18),12)+arc(13,pi/2+asin(4/13),pi-a,7)+[(-18,4),(-18,0)]
                p.prism(T,[(sign*z,sign*y) for z,y in outer+inner[::-1]],'x',-270-hi,-270-lo)


def ram(name,length,reach):
    rod=name+'_Rod'
    c,e=[V(nodes[k]['at'])*1000 for k in [name,rod]]
    d=(e-c).normalized()
    lift=name=='Lift_Ram'
    pump=name=='Pump'
    a=6 if pump else 11
    r=31 if lift else 14
    q=12 if lift else 6
    with node(name):
        shaft(S,c.x-a,c.x+a,c.y,c.z,12,5 if pump else 7,16,1)
        start=11 if pump else 19
        turn(S,c,d,[(7,9 if pump else 10),(start+4,9 if pump else 10)])
        turn(D,c,d,[(start,r-2),(start+2,r),(start+9,r),(start+11,r-2),
                    (length-15,r-2),(length-13,r),(length-3,r),(length,r-3)],q+1)
        turn(B,c,d,[(length-5,q+3),(length-1,q+3),(length,q+2)],q+.7)
        turn(T,c,d,[(start+12,r-1),(start+17,r-1)],r-3)
        if lift:
            turn(S,c,d,[(17,9),(21,21),(25,21)])
            up=d.cross(V(X))
            for i in [-1,1]:
                for j in [-1,1]:
                    base=c+V(X)*i*20+up*j*20
                    turn(T,base,d,[(22,2.5),(length-5,2.5)],0,12)
                    stud(base+d*(length-6),d,3.7,4)
                stud(c+d*(43+i*13)+V(X)*i*27,(i,0,0),6,4,B)
    with node(rod):
        shaft(S,e.x-a,e.x+a,e.y,e.z,11 if pump else 12,6,16,1)
        turn(T,e,-d,[(8,q),(reach,q)])
        turn(B,e,-d,[(11,q+1),(19,q+1)],q-.5,12)

def post(v):
    prefix='V' if v else 'Heel'
    motion='V_Post' if v else 'Heel_Front'
    y=992.9 if v else 1730.8
    a=80 if v else 72
    b=45 if v else 50
    z=180.8
    with node(prefix+'_Foot'):
        shaft(T,-a-13,a+(11 if v else 13),y,z,13.8,0,16,2)
        if v:
            turn(B,(0,y,z),X,[(89,7),(91,7),(92,4),(94,5)],0,12)
        for i in [-1,1]:
            u,w=(950,1045) if v else (1690,1930)
            plate(D,i*a,i*(a+6 if v else a+14),[(u,95),(w,95),(w,180),(w-22,205),(u+20,205),(u,179)])
            if v:
                plate(S,i*85,i*90,[(y+ds,z+dz) for ds,dz in
                      [(-33,-16),(-26,-24),(26,-24),(33,-16),(33,15),(26,23),(-26,23),(-33,15)]],1)
                for ds in (-24,24):
                    for dz in (-14,14):
                        stud((i*89,y+ds,z+dz),(i,0,0),6,4.5)
                box(S,i*84,i*102,975,1015,98,130)
                box(S,i*94,i*140,970,1020,95,133)
                for f in [981,1009]: stud((i*119,f,133),Z,10,10)
            else:
                shaft(T,i*73,i*112,y+160,z,14,0,16,1)
            # Stop faces follow the working lean.
            back=1045 if v else 1774
            h=260 if v else 240
            s0=y+(30 if v else 20)/cos(radians(3))
            plate(S,i*(b if v else 52),i*(a+1),[(s0+(h-z)*tan(radians(3)),h),(back,h),(back,176),(s0,176)],1)
            u,w=(1335,1375) if v else (1405,1445)
            box(D,i*12,i*22,u,w,110,140)
            shaft(B,i*12,i*22,1350 if v else 1430,125,10,4,12)
    with node(motion):
        shaft(Y,-b,b,y,z,25 if v else 23,14.5,20,2)
        shaft(T,-20,20,y-41.3,137.3,7.8)
        for i in [-1,1]:
            plate(D,i*12,i*22,[(y-50,130),(y-34,130),(y+8,173),(y-6,189),(y-50,145)])
        for i in [-1,1]:
                if v:
                    box(Y,i*45,i*75,y-29,y+29,181,1029,4)
                    back_rib(i,60,13,[(1021.2,282),(1040,301),(1046,340),(1067,450),(1024,799)],
                             [(1034,301),(1040,340),(1061,450),(1021.2,773)],1021.9)
                    shaft(Y,i*45,i*75,y,z,30,14.5,20,2)
                    for h in [233,975]:
                        box(O,i*46,i*74,y-30,y+30,h,h+16)
                else: heel_link(i,50,y)
        if v:
            box(S,-46,46,y-15,y+15,601,640,3)
            box(D,-90,90,y-28,y+28,996,1050,4)
            for i in [-1,1]:
                plate(Y,i*82,i*91,[(911,1107),(965,1026),(1020,1026),(1074,1112),
                                  (1074,1142),(1035,1142),(992,1100),(954,1136),(911,1136)],2)
                s,h=(1052.8,1130.9) if i==1 else (933,1124.7)
                shaft(T,-80,80,s,h,26,13,24,2)
                shaft(B,-92,92,s,h,12,0,16,1)
                for j in [-1,1]:
                    stud((j*89,s,h),(j,0,0),8,5)
                    stud((j*89,y+i*14,1038),(j,0,0),9,5)
        else:
            shaft(S,-51,51,y,480.8,14,0,16,2)
    if not v:
        with node('Heel_Rear'):
            for i in [-1,1]: heel_link(i,90,y+160)
        with node('Heel_Pad'):
            box(S,-140,140,1661,1920,814.8,826,2)
            box(R,-138,138,1663,1918,826,834.8,2)
            shaft(T,-85,85,y,784.8,12,0,16,1)
            for i in [-1,1]:
                plate(D,i*72,i*86,[(1706,815),(1706,783),(1724,765),(1895,765),(1910,780),(1910,815)])
                shaft(T,i*73,i*112,y+160,784.8,12,0,16,1)
    ram(prefix+'_Ram',269 if v else 209,288 if v else 228)

def back_rib(i,x,r,outline,inside,seam):
    # Inset web under the wider cap. The V cap runs out into the leg at the top.
    root=outline[0][0]
    top=outline[-1][1]
    plate(Y,i*(x-r+4),i*(x+r-4),outline[:1]+[(s-4,z) for s,z in outline[1:-1]]+
          [(root,inside[-1][1])],1)
    cap=outline[1:]+([(root,top)] if inside[-1][1]<top else [])+inside[::-1]
    plate(Y,i*(x-r),i*(x+r),cap,2 if r==13 else 1)
    for side in (-1,1):
        turn(O,(i*(x+side*(r-4)),seam,0),Z,[(outline[0][1]+10,2),(inside[-1][1]-6,2)],0,8)

def heel_link(i,a,y):
    s,h=(1746,450) if a==50 else (1906,600)
    top=559 if a==50 else 719
    back_rib(i,a+10,8,[(s,257),(s+24,278),(s+24,h),(s+6,top)],
             [(s+18,278),(s+18,h),(s,top)],y+18)
    box(Y,i*(a+1),i*(a+19),y-18,y+18,181,785,3)
    box(O,i*(a+17),i*(a+20),y-9,y+9,225,740,1)
    for h in [180.8,784.8]:
        shaft(Y,i*a,i*(a+20),y,h,20,14.5,16,1)
        shaft(B,i*(a+1),i*(a+19),y,h,16,14,12)
        for j in [-1,1]:
            stud((i*(a+17),y+j*8,h+(30 if h<200 else -30)),(i,0,0),5,3)


def guide(i,y):
    # Capsule split on its centreline. Offset bronze running surfaces.
    for j in [-1,1]:
        def edge(r):
            def pt(t,u):
                return (y+(-t+j*u)/sqrt(2),135+(t+j*u)/sqrt(2))
            return [pt(-r*cos(k*pi/12),r*sin(k*pi/12)) for k in range(7)]+[
                    pt(60+r*sin(k*pi/12),r*cos(k*pi/12)) for k in range(7)]
        # Join the two halves at the tangent endpoints.
        corners=([(y-85,220),(y-110,195),(y-110,110),(y-85,85),(y+50,85)] if j<0 else
                 [(y-85,220),(y+45,220),(y+70,195),(y+70,105),(y+50,85)])
        plate(D,i*197,i*220,edge(24)+corners,2.4)
        plate(B,i*195,i*219,edge(20.55)+edge(25)[::-1],0)
    for f,h in [(-82,192),(42,169)]:
        stud((i*199,y+f,h),(-i,0,0),9,3)

def wheels(i,y,name):
    x=i*420
    with node('Fork_'+name):
        turn(T,(x,y,238),Z,[(0,30),(6,30),(8,28)],0,16)
        box(D,x-34,x+34,y-45,y+45,230,238)
        box(G,x-25,x+25,y+10,y+42,226,232,1)
        for j in [-1,1]:
            for k in [-1,1]:
                arc=[(y+11*cos(t*pi/6),110+k*11*sin(t*pi/6)) for t in range(7)]
                edge=[(y-25,110),(y-30,226),(y+30,226),(y+25,110)] if k>0 else [(y-25,110),(y-12,85),(y+12,85),(y+25,110)]
                plate(S,x+j*26,x+j*34,arc+edge,0)
            shaft(B,x+j*27,x+j*33,y,110,17,10.5,12)
    with node('Wheel_'+name):
        shaft(R,x-20,x+20,y,110,110,81,24,5)
        shaft(S,x-19,x+19,y,110,85,73,24,3)
        shaft(D,x-17,x+17,y,110,36,0,16,4)
        for k in range(6):
            with p.frame(Matrix.Translation((x,y,110)) @ kit.rot(X,k*60)):
                plate(S,-12,12,[(-15,30),(-10,76),(10,76),(15,30)],2)
                for j in [-1,1]: stud((j*16,0,25),(j,0,0),5,4)
        shaft(T,x-39,x+39,y,110,9,0,12)
        for j in [-1,1]:
            shaft(T,x+j*34,x+j*40,y,110,10,0,6)

def bed():
    with node('Cart'):
        box(S,-300,300,150,210,80,140,4)
        box(S,-300,300,2019,2050,80,220,4)
        box(S,-300,300,2000,2024,80,106)
        box(S,-300,300,2000,2024,135,220)
        for i in [-1,1]:
            window(i,70)
            for start,end in [(78,130),(130,2050)]:
                box(S,i*220,i*230,start,end,140,220,1)
                box(S,i*222,i*300,start,end,210,220,1)
                box(S,i*222,i*300,start,end,140,144,1)
            for y in [134,245,402,568,1016,1452,1640,1794,1925]:
                box(S,i*229,i*300,y,y+9,143,213)
            box(D,i*359.9,i*400,385,1665,141,219,4)
            for y in [385,1000,1625]:
                box(D,i*300,i*360,y,y+40,140,220,3)
                for h in [158,202]: stud((i*395,y+20,h),(i,0,0),10,4)
            for y in [500,1550]: guide(i,y)
            for y in [250,1800]:
                box(D,i*220,i*295,y-50,y+50,219,246,3)
                box(S,i*220,i*460,y-50,y+50,246,262,3)
                turn(T,(i*420,y,260),Z,[(0,16),(6,16)],0,12)
                stud((i*420,y,265),Z,14,10)
            box(S,i*291,i*400,1920,2050,140,220,4)
            for a in [328,382]:
                # Two half bores in each hinge cheek
                for j in [-1,1]:
                    arc=[(2120+12.5*cos(k*pi/12),240+j*12.5*sin(k*pi/12)) for k in range(13)]
                    outline=([(2050,240),(2050,160),(2108,160),(2145,210),(2145,240)] if j<0 else
                             [(2050,240),(2070,265),(2134,265),(2145,254),(2145,240)])
                    plate(D,i*a,i*(a+10),arc+outline,1)
            box(D,i*12,i*22,1970,2003,95,145)
            shaft(B,i*13,i*21,1985,120,10,4,12)
        box(D,392,476,2049.9,2190,200,220,3)
        for x in [-331.5,-294.5]:
            plate(D,x,x+6,[(1925,219),(1925,258),(1936,270),(1944,270),(1955,258),(1955,219)],1)
        shaft(T,-333,-287,1940,257,5)
        for y in [445,1045]:
            box(S,-410,-170,y-15,y+15,220,227)
            for x in (-280,-240):
                stud((x,y,226),Z,9,9)
            for x in [-389.6,-190.4]:
                box(D,x-19,x+19,y-14,y+14,226,236,1)
                box(D,x-20,x+20,y-15,y+15,235,284,3)
                box(R,x-19,x+19,y-14,y+14,284,294.5,2)
        # Feed line in the forward rebate of the rear crossmember
        turn(T,(-303,2009,160),X,[(0,10),(13,10)],0,12)
        stud((-293,2009,160),X,11,8)
        p.sweep(R,kit.fillet([V(t) for t in [(-292,2009,160),(-270,2009,160),(-231,2009,120),(-30,2009,120)]],12,4),7,12)
        for x in [-203,-85]:
            box(T,x-6,x+6,2001,2021,110,130,1)
        turn(T,(-30,2001,120),A,[(0,10),(20,10)],0,12)

def table():
    with node('Table'):
        for i in [-1,1]:
            box(Y,i*140,i*190,350,1960,95,164,4)
            for y in [500,1550]:
                shaft(T,i*189,i*217,y,135,20,0,24,1)
                stud((i*215,y,135),(i,0,0),10,3)
            box(D,i*12,i*22,1830,1857,88,112)
            shaft(B,i*13,i*21,1845,100,9,4,12)
            for y in [376,995,1390,1720,1815,1900]:
                turn(D,(i*164,y,162),Z,[(0,16),(13,16)],6,12)
        for y,w,h in [(350,400,140),(1375,1405,140),(1800,1830,150)]:
            box(Y,-142,142,y,w,96,h,3)
            for i in [-1,1]:
                box(O,i*105,i*139,y+1,w-1,h-9,h-1)
                stud((i*120,(y+w)/2,h-6),Z,8,4)


def bar():
    y,h=2221.2,831.4
    with node('Bar'):
        d=V((0,130,760)).normalized()
        for i in [-1,1]:
            x=i*360
            c=V((x,2120,240))
            shaft(Y,i*339,i*381,2120,240,22,0,16,2)
            if i==1:
                turn(Y,c,d,[(0,19),(32.5,19)])
                shaft(Y,341,376,2129,290,27,17,24)
                shaft(Y,375,379,2129,290,27,24,24)
                turn(T,(0,2129,290),X,[(376,25),(379,25),(380,24)],17,24)
                for t in (30,71):
                    turn(Y,c,d,[(t-2,19),(t,19.6),(t+2,19)])
            turn(Y,c,d,[(69 if i==1 else 0,19),(88,19),(99,15),(741,15),(752,19),(770,19)])
            for t in [88,735]:
                turn(D,c,d,[(t,19),(t+3,19.8),(t+19,19.8),(t+21,18)],0,16)
        shaft(G,-420,420,2250,1000,17,0,20,3)
        for i in [-1,1]:
            for x in [208,316,405]: shaft(T,i*x,i*(x+5),2250,1000,17,0,16,1)
        box(D,-197,-80,2233,2250,983,998)
        shaft(T,-325,-339,2120,240,12)
        plate(D,-326,-318,[(2096,282),(2110,238),(2129,242),(2110,285)],1)
        shaft(T,-325,-302,2104.61,282.29,6)
        shaft(S,382,415,y,h,60,0,24,3)
        shaft(S,414,436,y,h,60,22,24,2)
        shaft(Y,436,448,y,h,50,42,24,1)
        c=V((360,y,h))
        with p.frame(Matrix.Translation(c) @ kit.rot(X,-degrees(atan2(130,760)))):
            for i in [-1,1]:
                box(D,i*.5,i*23,-25,25,-43,43,3)
                for j in [-1,1]:
                    stud((-22,i*16,j*32),(-1,0,0),6,6)
        c=V((360,2120,240))
        f=V((0,-d.z,d.y))
        p.sweep(R,[c+d*75+f*10,c+d*85+f*15.6,c+d*562+f*15.6],4,12)
        for t in [132,291,472]:
            turn(T,c,d,[(t,19.9),(t+9,19.9)],14,16)
    with node('Button_Cap'):
        shaft(G,426,448,y,h,20)
        turn(G,(0,y,h),X,[(447,39),(448,40),(452,40),(455,39),(457,36)],0,24)
        plate(Y,456,460,[(y+s,h+z) for s,z in
              [(-7,23),(7,23),(7,-3),(17,-3),(0,-23),(-17,-3),(-7,-3)]],.5)

def cart():
    bed()
    table()
    bar()
    ram('Lift_Ram',105,119)
    ram('Pump',110,139)
    for i in [-1,1]:
        for y in [250,1800]:
            wheels(i,y,('F' if y==250 else 'R')+('R' if i==1 else 'L'))

MODELS={'arm_cart':cart,'cart_v_post':lambda:post(True),'cart_heel_post':lambda:post(False),
        'cart_trestles':trestles,'axle_catcher':catcher,'dock_strips':dock}

def build(n):
    global nodes,objects
    nodes=SPEC[n]['nodes']
    objects={}
    MODELS[n]()
    for k,(parent,pos,angle) in SPEC[n]['empties'].items():
        kit.obj(k,at=at(*pos),m=kit.rot(A,angle),parent=objects[parent])
    return objects

names=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else list(MODELS)
for n in names:
    if n == "sheet": continue
    kit.reset()
    build(n)
    kit.export(n)


def sheet():
    import numpy as np
    out=HERE/'work/cart'
    out.mkdir(exist_ok=True,parents=True)
    board=np.ones((1200,1800,4),dtype=np.float32)*.84
    kit.reset()
    scene=bpy.context.scene
    scene.render.engine='CYCLES'
    scene.cycles.samples=12
    scene.cycles.use_denoising=True
    scene.render.resolution_percentage=100
    scene.render.image_settings.file_format='PNG'
    scene.world=bpy.data.worlds.new("Overcast")
    scene.world.color=(.86,.91,.97)
    scene.view_settings.view_transform='AgX'
    scene.view_settings.look='AgX - Medium High Contrast'
    bpy.ops.object.light_add(type='SUN',location=(3,-4,6))
    sun=bpy.context.object
    sun.data.energy=3
    sun.data.angle=.38
    sun.rotation_euler=(.55,.45,-.3)
    bpy.ops.mesh.primitive_plane_add(size=200)
    floor=bpy.context.object
    grey=bpy.data.materials.new("Floor")
    grey.diffuse_color=(.32,.35,.39,1)
    floor.data.materials.append(grey)
    bpy.ops.object.camera_add()
    camera=scene.camera=bpy.context.object
    camera.data.clip_start=.005
    rigs={n:build(n) for n in MODELS}
    cart,v,heel,stands,cage,stop=rigs.values()
    bpy.context.view_layer.update()
    # Work in shop coordinates for lighting and framing.
    if cart['Cart'].dimensions.z>1.8:
        for parts in rigs.values():
            for obj in parts.values():
                if obj.parent is None: obj.rotation_euler.x+=pi/2
    bpy.context.view_layer.update()
    def move(obj,vec):
        m=obj.matrix_world.copy()
        m.translation+=V(vec)
        obj.matrix_world=m
        bpy.context.view_layer.update()
    def swing(obj,angle):
        m=obj.matrix_world.copy()
        loc=m.translation.copy()
        m=Matrix.Rotation(radians(angle),4,'X')@m
        m.translation=loc
        obj.matrix_world=m
        bpy.context.view_layer.update()
    def pose(flat):
        angle=90 if flat else -3
        delta=angle+3 if flat else angle
        for obj in [v['V_Post'],heel['Heel_Front'],heel['Heel_Rear']]: swing(obj,delta)
        pad=heel['Heel_Pad']
        goal=heel['Heel_Front'].matrix_world.translation+V((0,.08-.604*sin(radians(angle)),.604*cos(radians(angle))))
        move(pad,goal-pad.matrix_world.translation)
        for obj in [cart['Table'],v['V_Foot'],heel['Heel_Foot']]:
            move(obj,V((0,-.0424,.0424))*(-1 if flat else 1))
        if flat: swing(cart['Bar'],-77.3)
        for rig,key in [(v,'V_Ram'),(heel,'Heel_Ram'),(cart,'Lift_Ram'),(cart,'Pump')]:
            a,b=rig[key],rig[key+'_Rod']
            new=b.matrix_world.translation-a.matrix_world.translation
            info=next(m['nodes'] for m in SPEC.values() if key in m['nodes'])
            old=V(info[key+'_Rod']['at'])-V(info[key]['at'])
            for obj in [a,b]:
                m=obj.matrix_world.copy()
                m.translation=V()
                obj.matrix_world=Matrix.Translation(obj.matrix_world.translation)@old.rotation_difference(new).to_matrix().to_4x4()@base[obj]
        bpy.context.view_layer.update()
    base={o:o.matrix_world.to_3x3().to_4x4() for rig in rigs.values() for o in rig.values()}
    def shot(index,visible,target,eye,width,persp=False):
        for rig in rigs.values():
            for o in rig.values():
                o.hide_render=all(rig is not r for r in visible)
        camera.location=eye
        camera.rotation_euler=(V(target)-V(eye)).to_track_quat('-Z','Y').to_euler()
        camera.data.type='PERSP' if persp else 'ORTHO'
        camera.data.lens=30
        camera.data.ortho_scale=width
        w,h=(596,596) if index in (0,1,4) else (596,296)
        x,y=[(0,600),(600,600),(1200,900),(1200,600),(0,0),(600,300),(600,0),(1200,300),(1200,0)][index]
        scene.render.resolution_x=w
        scene.render.resolution_y=h
        path=out/f'{index}.png'
        scene.render.filepath=str(path)
        bpy.ops.render.render(write_still=True)
        pic=bpy.data.images.load(str(path))
        board[y+2:y+2+h,x+2:x+2+w]=np.array(pic.pixels[:]).reshape(h,w,4)
        bpy.data.images.remove(pic)
    pose(False)
    shot(0,[cart,v,heel],(0,1.52,.56),(.39,2.98,1.64),2.6,True)
    shot(1,[cart,v,heel],(0,1.13,.53),(-2.2,-1.92,2.13),2.28)
    shot(4,[v],(0,1,1.125),(.55,.58,1.51),.37)
    pose(True)
    shot(2,[cart,v,heel],(0,1.47,.2),(2.8,2.35,1.38),3.38)
    shot(3,[cart],(.329,.31,.125),(1.2,-.05,.59),.807)
    swing(cart['Bar'],77.3)
    shot(5,[cart,stands],(0,.98,.4),(3,2.2,1.97),3.06)
    move(cage['Catcher'],(0,0,.136))
    move(cage['Draw_Rod'],(.68,0,0))
    shot(6,[cage],(-.56,0,.13),(.83,-2,.95),1.91)
    move(cart['Cart'],(0,-.4468,.02))
    shot(7,[cart,stop],(.26,-.445,.18),(.57,-.91,.51),.59)
    # Section view only. Remove the near table stringer to expose its roller.
    import bmesh
    mesh=cart['Table'].data
    bm=bmesh.new()
    bm.from_mesh(mesh)
    remove={v for v in bm.verts if abs(v.co.x)<.188}
    todo=list(remove)
    while todo:
        v=todo.pop()
        for edge in v.link_edges:
            adjacent=edge.other_vert(v)
            if adjacent not in remove:
                remove.add(adjacent)
                todo.append(adjacent)
    bmesh.ops.delete(bm,geom=list(remove),context='VERTS')
    bm.to_mesh(mesh)
    bm.free()
    shot(8,[cart],(.208,.036,.168),(.015,.038,.196),.321,True)
    img=bpy.data.images.new('Sheet',width=1800,height=1200)
    img.pixels.foreach_set(board.ravel())
    img.filepath_raw=str(out/'sheet.jpg')
    img.file_format='JPEG'
    scene.render.image_settings.quality=96
    img.save()

if 'sheet' in names:
    sheet()

