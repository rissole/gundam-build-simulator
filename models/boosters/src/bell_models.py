"""Nozzle bell, group 07. Coordinates in assembled bell metres.

blender -b --factory-startup --python-exit-code 1 --python models/boosters/src/bell_models.py -- bell
Append drawing numbers for checks without saving.
"""
import sys
sys.path.insert(0,'models/boosters/src')
from boosters import *
import bell as B
import chamber as C
from curved import field, steps


def prepare(ids):
    # The pressure test defines each whole circle of holes with a single
    # distance function. Cut the two patterns explicitly, including the
    # spare lip holes. The last spot repeats the first in the next sector.
    if 'BP-262' in ids:
        channels()
    if 'BP-256' in ids:
        # The retainer's groove has 0.30 mm radial clearance. The flats
        # of a coarse bore leave less than the retainer's outside radius.
        groove=B.SHAPE['BP-256'].cut[-2]
        groove.spec=(*D.solid(groove)[:-1],120)
    if 'BP-267' in ids:
        p=B.SHAPE['BP-267']
        # The lip clears the wedges and the rib feet by standing on
        # eighteen 1.5 mm lands on the coolant ring. Drill right through
        # each land with the original lip screw pattern.
        p.add.extend(B.post(a+step,rad,-1.4465,-1.444,.0065)
                     for step in range(0,360,60) for a,rad in B.liphole)
        spots=[B.foot,[(a,rad,.0042) for a,rad in B.liphole[:2]]]
        p.cut[:2]=[B.post(a+b,rad,c.lo[2],c.hi[2],bore)
                   for c,row in zip(p.cut[:2],spots)
                   for a,rad,bore in row for b in range(0,360,30)]

    # Round the radial bores enough to clear the eyes and the roller pins,
    # and the three underside ports to clear plugs and relief valve.
    for pn,n in [('BP-251',8),('BP-267',3)]:
        if pn in ids:
            for c in B.SHAPE[pn].cut[-n:]:
                spec=D.solid(c)
                assert spec[0]=='turn'
                c.spec=(*spec[:-1],32)


def radial(a,z,d):
    return B.pol(a,d,z)


def recess(o,a,b,z1,z2,inner,outer,slope=(1,.005)):
    return field(r,o,radial,steps(a,b,5),[z1,z2],inner,outer,slope,lambda *p:p)


def neck(o):
    # Leave solid piers between the eyes and the four roller seats. The
    # ledges above and below these rebates carry the full seal diameters.
    r.cut(o,*[recess(o,a+5,a+40,-.097,.149,.4495,.461,(2,.012))
              for a in range(0,360,45)])
    r.paint(o,'K.Frame',lambda p,n: .448<math.hypot(p.x,p.y)<.450 and -.098<p.z<.15)


def sleeve(o):
    # Rolled copper lining. Keep the full collar flat on the 3.2 mm step.
    profile=[(-.210,.404),(-.209,.405),(-.160,.405),(-.160,.418),
             (-.1568,.418),(-.1568,.405),(.2035,.405),(.2045,.404),
             (.2045,.402),(.2035,.401),(-.209,.401),(-.210,.402)]
    r.swap(o,build(('turn',B.O,B.UP,profile,80),r.parts[o.name].home))
    r.as_drawn(o.name,'The copper sleeve must slide under all four pins and seat on both sides of its collar.')


def upper(o):
    # Twelve webs on the back of the collector run out from the bolt
    # circle. Leave the dovetail for the plate retainer at full depth.
    r.cut(o,*[field(r,o,lambda u,v,d:B.pol(v,u,d),[.474,.542],
                    steps(a+3,a+27,5),-.139,-.126,(.006,2),lambda *p:p)
              for a in range(0,360,30)])
    r.cut(o,*[recess(o,a+4,a+26,-.201,-.153,.552,.56)
              for a in range(0,360,30)])
    r.paint(o,'K.Steel',lambda p,n: abs(p.z+.16)<.0001 or abs(p.z+.2165)<.0001)


def wall(o):
    # The wall's thin rolled sheet and its folded edges are bearing
    # surfaces for tubes, strip and shield. Break the two exposed corners
    # of the tongue where the panel is fed through the ring.
    # A flat spot behind the stud lets the ears sweep past the slant
    # of the wall. Keep 0.35 mm clearance behind the locked ears.
    stud=B.W(B.STUD)
    spot=B.spin([B.spoke(stud+.00465,stud+.012,B.STUD,.010,m=24)],15)[0]
    r.cut(o,build(D.solid(spot),r.parts[o.name].home))
    # Split the faces at the folded seams before tapering the adjacent
    # panels so no concave boundary spans two different planes.
    mesh=bmesh.new()
    mesh.from_mesh(o.data)
    taper=[f for f in mesh.faces if len(f.verts)>4 and
           any(abs((v.co+o.location).z+1.343)<.00001 for v in f.verts)]
    bmesh.ops.triangulate(mesh,faces=taper)
    mesh.to_mesh(o.data)
    mesh.free()
    for v in o.data.vertices:
        p=v.co+o.location
        x=p.xy.length
        # Dress the foot into the polygonal tube plate bore. Ease the
        # lower edge under the last straight stretch of the tube tails.
        if p.z>-.241 and x>.4369:
            v.co.xy-=p.xy*(.00015/x)
        if abs(p.z+1.343)<.00001 and x>.772 and .5<math.degrees(math.atan2(p.y,p.x))<29.5:
            v.co.xy-=p.xy*(.00125/x)
    o.data.update()
    for s in (1,-1):
        points=[(s*y,z) for y,z in ((.011,-1.480),(.022,-1.480),(.022,-1.469))]
        tool=B.spin([B.prism(points,'x',.75,.77)],15)[0]
        r.cut(o,build(D.solid(tool),r.parts[o.name].home))
    r.paint(o,'K.Steel',lambda p,n: p.z<-1.344 or
            abs(math.degrees(math.atan2(p.y,p.x))-15)>14.6)
    r.as_drawn(o.name,'Both folded seams and the panel thickness follow the curve between the tube banks and the copper petals.')


def channels():
    """Close the drawn sweeps with matching inside profiles, through both bars.

    The schematic caps each outside wall. Its distance function specifies
    the 2.2 mm wall but omits the actual bores from the faces. On a corner
    cut the adjoining tubes at their common bisector plane, retaining their
    full section right up to the bend and a straight parallel tail.
    """
    p=B.SHAPE['BP-262']
    outs=[]
    for a,offset,radius in B.TUBES:
        line=[(B.RT,-.236),(B.RT,-.262),
              *[(B.W(z)+offset,z) for z in (-.300,-.400,-.517,-.650,-.800,-1.,-1.2,-1.33)],
              (B.RB+offset,-1.385)]
        def sweep(rad,extend=0):
            points=[Vector(q) for q in line]
            normals=[(v-u).normalized().orthogonal() for u,v in zip(points,points[1:])]
            rows=[]
            for i,v in enumerate(points):
                first=normals[max(i-1,0)]
                last=normals[min(i,len(normals)-1)]
                across=(first+last)/(1+first.dot(last))
                if i==0:
                    v.y+=extend
                if i==len(points)-1:
                    v.y-=extend
                row=[]
                for k in range(12):
                    t=math.pi*k/6
                    x,z=v+across*(rad*math.cos(t))
                    row.append(C.plus(B.pol(a,x,z),B.pol(a+90,rad*math.sin(t))))
                rows.append(row)
            return [rows[0],rows[-1]]+[[u[j-1],u[j],v[j],v[j-1]]
                    for u,v in zip(rows,rows[1:]) for j in range(len(u))]
        outs.extend(sweep(radius))
        faces=sweep(radius-.0022,.003)
        # Use the tube centre-line for the bore, also where a brazing
        # bar would otherwise fill the mouth.
        def bore(q,line=line,rad=radius-.0022,a=a):
            c,s,_=B.pol(a,1)
            x,y,z=c*q[0]+s*q[1],c*q[1]-s*q[0],q[2]
            best=9
            for (x0,z0),(x1,z1) in zip(line,line[1:]):
                u,v=x1-x0,z1-z0
                t=min(1,max(0,((x-x0)*u+(z-z0)*v)/(u*u+v*v)))
                best=min(best,(x-x0-t*u)**2+(z-z0-t*v)**2)
            return min(rad-math.sqrt(best+y*y),line[0][1]-z+.003,z-line[-1][1]+.003)
        hole=B.kit._hull([v for f in faces for v in f],bore,faces)
        hole.spec=('faces',faces)
        p.cut.append(hole)
    p.add[0].spec=('faces',outs)


def bank(o):
    # Join without the automatic stock allowance. A tenth of a
    # millimetre extra on the lower bar overhangs the seal.
    add,cut=D.solids(B.SHAPE[o.name])
    tools=[build(spec,r.parts[o.name].home) for spec in add]
    r.swap(o,tools[0])
    r.join(o,*tools[1:])
    r.holes(o)
    # The inner edge of the middle hoop's lower reinforcing flange
    # crosses the straight drop from the bend by 0.39 mm. Set the
    # entire bend inward, preserving wall thickness and both bar seats.
    for v in o.data.vertices:
        p=v.co+o.location
        if abs(p.z+.800)<.005:
            v.co.xy-=p.xy*(.00058/p.xy.length)
    o.data.update()
    r.as_drawn(o.name,'Six brazed tubes with the full cooling bores and 2.2 mm walls at the bends.')
    r.paint(o,'K.Steel',lambda p,n: p.z>-.25 or -1.346<p.z<-1.332)


def lower(o):
    # Stiffening webs between the panel tongues leave the inner and
    # outer skins of the coolant return unbroken.
    r.cut(o,*[recess(o,a+3,a+27,-1.424,-1.369,.815,.83,(2,.008))
              for a in range(0,360,30)])
    r.paint(o,'K.Steel',lambda p,n: abs(p.z-B.RING[0])<.0001 or abs(p.z-B.RING[1])<.0001)


def petal(o):
    # Shallow pressed ribs run with the gas stream on either side of the
    # stud. Move both skins together. The shingled edges, pressed stud seat
    # and upright end inside the rim stay on the original curve.
    centre=15 if o.name=='BP-271' else 45
    for v in o.data.vertices:
        p=v.co+o.location
        az=abs(math.degrees(math.atan2(p.y,p.x))-centre)
        if (2<az<8 if centre==15 else 4<az<10) and -1.205<p.z<-.29:
            d=(.00255 if centre==15 else .00235)/math.hypot(p.x,p.y)
            v.co.x-=p.x*d
            v.co.y-=p.y*d
    o.data.update()


def lip(o):
    # Four open handholds. Machine a tapered thumb rest in each bridge.
    # Leave the continuous roller track at radius 800 and the screwdriver
    # access through the heel of the extrusion untouched.
    r.cut(o,*[recess(o,B.SEG+a-2.7,B.SEG+a+2.7,-1.497,-1.47,.8518,.864,(.6,.005))
              for a in (-15,0,15)])
    # Shallow pockets on the ledge above the grips alternate with the
    # little rectangular sockets for the ribs. Keep the screw seats flat.
    r.cut(o,*[field(r,o,lambda u,v,d:B.pol(v,u,d),[.825,.841],
                    steps(B.SEG+a-5.8,B.SEG+a+5.8,3),-1.4496,-1.442,(.002,.6),
                    lambda *p:p) for a in (-15,0,15)])
    # Pockets run inside the 800 mm roller track. Keep full-thickness
    # spokes under the webs, outside the screw access holes.
    r.cut(o,*[field(r,o,lambda u,v,d:B.pol(v,u,d),[.771,.795],
                    steps(B.SEG+a-7,B.SEG+a+7,4),-1.526,-1.534,(.002,.7),
                    lambda *p:p) for a in (-22.5,-7.5,7.5,22.5)])
    r.paint(o,'K.Steel',lambda p,n: abs(p.z+1.53)<.0001)


DRAWINGS={'251':neck,'255':sleeve,'256':upper,'259':wall,'262':bank,
          '267':lower,'271':petal,'272':petal,'275':lip}


if __name__=='__main__':
    sys.stdout.reconfigure(line_buffering=True)
    name,*pick=sys.argv[sys.argv.index('--')+1:]
    sys.argv=sys.argv[:sys.argv.index('--')]
    assert name=='bell'
    ids=['BP-'+k for k in pick or DRAWINGS]
    prepare(ids)
    r=Run('boosters_'+name,ids)
    for pn in ids:
        print('shape',pn)
        r.shape(pn,DRAWINGS[pn[3:]])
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
