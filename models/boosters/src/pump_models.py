"""Booster pump castings, rotors and ducting, design P,Q,A in metres.

blender -b --factory-startup --python-exit-code 1 --python models/boosters/src/pump_models.py -- pump
Append drawing numbers for a geometry check without saving.
"""
import sys
sys.path.insert(0, 'models/boosters/src')
from boosters import *
import pump as P
from curved import field, steps, rings


def xyz(x,y,z):
    return x,y,z


def recess(o,ri,ro,a,b,floor,out,slope=2):
    return field(r,o,P.at,[ri,ro],steps(a,b,8),floor,out,(.002,slope),xyz)


def turn(o,profile,n=48,at=P.O):
    """Axial section as (height, radius), already including mouth chamfers."""
    return build(('turn',at,P.UP,profile,n),r.parts[o.name].home)


def disc(o):
    # Keep the full blade slot and spring ring depth on the rim and leave
    # webs leading out from the nine fasteners to the root of each tooth.
    r.cut(o,*[recess(o,.048,.078,a+4,a+36,z,out)
              for a in range(0,360,40)
              for z,out in [(-.819,-.812),(-.824,-.831)]])


def bucket(o):
    # A turned-back exhaust edge, broad at the blade root and narrowing
    # towards its tip. Keep the square root intact for the spring retainer.
    shape = [(-10.9,-7.8),(-9.3,-9.5),(-4.7,-8.1),(0,-5.9),
             (4.8,-2.1),(5.4,-.5),(5.1,.7),(3,.8)]
    q = P.place(o.name)
    r.swap(o,build(D.solid(q.add[0]),r.parts[o.name].home))
    for side in (-1,1):
        r.join(o,rings(r,o,[[(x,u*.001*k+dy,-.822+side*v*.001*k)
                              for u,v in shape] for x,k,dy in
                             [(.1052,1.,0),(.1375,.93,.0008),(.139,.82,.0008)]],xyz))


def exhaust(o):
    # Each cast fin carries into the rim on both sides of the window.
    # Stay clear of the lower screw threads and the upper dowel pattern.
    r.cut(o,*[recess(o,.154,.175,a+5,a+40,-.834,-.826)
              for a in range(0,360,45)])
    r.cut(o,*[recess(o,.1595,.173,a-9,a+13,-.778,-.784)
              for a in range(0,360,40)])
    r.cut(o,turn(o,[(-.826,.154),(-.822,.1493),(-.816,.1493),(-.812,.154),
                    (-.812,.157),(-.826,.157)]))


def frame(o):
    # Flutes around both decks, interrupted at the roots of the three legs.
    r.cut(o,*[recess(o,ri,ro,a+6,a+114,z,end,3)
              for a in P.FEET for ri,ro,z,end in
              [(.052,.136,-.762,-.753),(.086,.111,-.673,-.681)]])
    for a in P.FEET:
        def along(x,y,z):
            return tuple(i+j for i,j in zip(P.at(x,a,z),P.at(y,a+90,0)))
        r.cut(o,field(r,o,xyz,[.063,.219],[-.008,.008],-.703,-.691,
                      (.010,.003),along))


def impeller(o):
    # Pocket the back of the wheel between seven broad spokes. Keep
    # a continuous outer rim and full thickness at the spline boss.
    z=P.IMP
    # Seat the foot of the wheel over the last millimetre of the
    # shaft's 30 mm bearing journal before the splines begin.
    r.cut(o,turn(o,[(z-.002,0),(z-.002,.0155),(z+.0014,.0155),(z+.0014,0)],40))
    stride=360/P.NI
    r.cut(o,*[recess(o,.037,.090,i*stride+5,(i+1)*stride-5,
                      z+.002,z-.003,4) for i in range(P.NI)])


def inducer(o):
    # The upper impeller goes on before the inducer, both from above.
    # pump_check.stack verifies these moving parts in their actual order.
    r.together(o.name,'p6: slide both impellers onto the shaft before the inducer')
    # Three helices. A raised leading edge and tapered exit follow the
    # decreasing hub radius. The radial key slot continues the full length.
    r.swap(o,turn(o,[(-.560,.011),(-.560,.020),(-.516,.0145),(-.516,.011)],32))
    helices=[]
    for i in range(3):
        rows=[]
        for k in range(29):
            t=k/28
            a=120*i+140*t
            z=-.5555+.035*t
            ri=.018-.0045*t
            ro=.0415-.001*(1-t)**6
            # The trailing half rolls forward at the tips so the
            # pitch falls as fuel enters the impeller.
            rows.append([P.at(rad,a,z+dz+.0038*math.sin(math.pi*t)*(rad-ri)/(.042-ri)) for rad,dz in
                         [(ri,-.0018),(ro-.002,-.0014),(ro,-.0005),
                          (ro,.0005),(ro-.002,.0014),(ri,.0018)]])
        m=rings(r,o,rows,xyz)
        bm=bmesh.new()
        bm.from_mesh(m)
        bmesh.ops.triangulate(bm, faces=bm.faces[:])
        bm.to_mesh(m)
        bm.free()
        helices.append(m)
    r.join(o,*helices)
    r.holes(o)


def volute(o):
    # Cast saddle ribs over the outside of the scroll at the bends.
    # Keep their heels outboard of the eight radial flow ports.
    ribs=[]
    # Leave the first three bends inside the delivery elbow unobstructed.
    for j in range(4,22):
        a=12+(348+P.AV)*j/22
        v=.014+.020*j/22
        def shell(x,angle,radius):
            radial,z=P.cs(angle)
            return tuple(y+w for y,w in zip(P.at(P.C+radial*radius,a,P.ZV+radius*z),
                                               P.at(x,a+90,0)))
        # Split at the two widest bends to stay inside the pump envelope.
        bands=[(-72,-40),(40,72)] if j in (10,11,16,17) else [(-72,72)]
        for start,end in bands:
            ribs.append(field(r,o,shell,[-.014,0,.014],steps(start,end,12),
                              v+.004,v-.0025,(.003,4),xyz))
    r.join(o,*ribs)
    # A reinforcing band over the mouth of the tangential delivery pipe.
    r.join(o,build(('turn',P.out(.153),P.D,
                    [(-.010,.032),(-.006,.0378),(.006,.0378),(.010,.032)],
                    32),r.parts[o.name].home))


def housing(o):
    # Make each bayonet ledge in one piece. Separate touching prisms at
    # the angle divisions leave a double wall in the exported collar.
    q=P.place(o.name)
    base=[build(D.solid(g),r.parts[o.name].home) for g in q.add[:4]]
    r.swap(o,base[0])
    r.join(o,*base[1:])
    r.join(o,*[field(r,o,P.at,[.0515,.064],steps(a,b,(b-a)/6),
                     -.5385,-.531,(0,0),xyz) for a,b in [(-57,47),(133,237)]])
    r.holes(o)
    # Fan-shaped cast recesses around the keyed elbow collar. The spokes
    # continue towards all eight screw bosses on the outer flange.
    r.cut(o,*[recess(o,.069,.093,a+4,a+41,-.553,-.545,3)
              for a in steps(22.5,337.5,45)])
    r.cut(o,turn(o,[(-.593,.136),(-.590,.132),(-.582,.132),(-.579,.136),
                    (-.579,.140),(-.593,.140)]))


def elbow(o):
    # The rib opposite the inlet doubles as a foot. Cast-through windows
    # stop short of the web directly behind the duct.
    def across(x,z,y):
        return x,y,z
    for s in (-1,1):
        r.cut(o,field(r,o,xyz,sorted([s*.029,s*.071]),[-.516,-.451],
                      -.060,-.043,(.006,.007),across))
    # Three annular strengthening bands on the horizontal neck.
    for y in (.073,.101,.129):
        r.join(o,build(('turn',(0,y,-.485),(0,1,0),
                         [(-.007,.039),(-.004,.043),(.004,.043),(.007,.039),
                          (.007,.038),(-.007,.038)],32), r.parts[o.name].home))


def scroll(o):
    # Three drawn spokes across the back of the central dish. The dish
    # sits below the nozzle plane and does not interrupt any gas channel.
    r.cut(o,*[recess(o,.018,.093,a+7,a+113,-.858,-.865,5)
              for a in (0,120,240)])
    # Reinforce the three webs below the centre of the dish.
    r.join(o,*[field(r,o,P.at,[.012,.090],steps(a-6,a+6,6),-.866,-.859,
                    (.002,1),xyz) for a in (0,120,240)])
    r.join(o,turn(o,[(-.869,0),(-.869,.016),(-.865,.020),(-.859,.020),(-.859,0)]))
    # A turned relief at the outer corner of the mounting flange.
    r.cut(o,turn(o,[(-.859,.168),(-.854,.173),(-.854,.179),(-.859,.179)]))


def outlet(o):
    # A rolled lower shoulder and a turned neck carrying two end lands.
    # This number is drawn about its own axis, placed at (+180,+180).
    r.cut(o,turn(o,[(-.883,.036),(-.878,.0342),(-.761,.0342),(-.755,.036),
                    (-.755,.041),(-.883,.041)],24))
    for a in range(0,360,90):
        def along(x,y,z):
            return tuple(i+j for i,j in zip(P.at(x,a,z),P.at(y,a+90,0)))
        r.cut(o,field(r,o,xyz,[.047,.060],[-.022,.022],-.890,-.880,
                      (.002,.005),along))


SHAPES={'101':disc,'102':bucket,'106':exhaust,'108':frame,'117':impeller,'120':inducer,
        '123':volute,'125':housing,'126':elbow,'129':scroll,'130':outlet}

if __name__=='__main__':
    sys.stdout.reconfigure(line_buffering=True)
    name,*pick=sys.argv[sys.argv.index('--')+1:]
    sys.argv=sys.argv[:sys.argv.index('--')]
    assert name=='pump'
    ids=['BP-'+k for k in pick or SHAPES]
    r=Run('boosters_'+name,ids)
    for pn in ids:
        print('shape',pn)
        SHAPES[pn[3:]](r[pn])
    if pick:
        bad=r.bad[:]
        for pn in ids:
            print(pn,triangles(r[pn].data),'limit',r.limit(pn))
            got=r.check(pn,r[pn].data)
            print(*got,sep='\n')
            bad.extend(got)
        ended(bad)
    else:
        r.finish(sheet=False)
