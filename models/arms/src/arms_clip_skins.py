"""AF2 open pressings in arm coordinates. Keep rear access and the free clip ends."""
import sys
sys.path.insert(0, 'models/arms/src')
from arms import *

r = Run('arms_clip_skins')


def half(o):
    dressed(o,.0011)
    r.paint(o,'K.Rubber',lambda p,n: math.hypot(p.y-.20,p.z+2.75)<.159)


def guard(o):
    dressed(o,.0008)
    r.paint(o,'K.Rubber',lambda p,n: abs(p.x)>.174 and abs(p.y-.380)<.0002 and n.y<-.9)


def extension(o):
    # Weld the two curled shoes and the thin span in one sweep.
    # Emit only boundaries, including the return on either side of each hoop.
    import pauldron
    from itertools import product
    from small import mesh
    xs = (1.95,1.98,2.59,2.62)
    radii = (.879,.883,.951,.963,1.020,1.024)
    angles = (-28,-25,-22,-19,-16,-15,-12)
    cells = set()
    for i,j,k in product(range(3),range(5),range(6)):
        if i==1:
            keep = j==2 and k<5
        else:
            keep = (1<=j<=3 and k<=4) or (j in (0,4) and k>=4)
        if keep:
            cells.add((i,j,k))
    points,faces,index = [],[],{}
    def vertex(key):
        if key not in index:
            i,j,k = key
            a = math.radians(angles[k])
            v = pauldron.point(xs[i],radii[j]*math.cos(a),14.4+radii[j]*math.sin(a))
            index[key] = len(points)
            points.append(r.local(o,v))
        return index[key]
    for c in sorted(cells):
        for axis,step in product(range(3),(-1,1)):
            near = list(c)
            near[axis] += step
            if tuple(near) in cells:
                continue
            face = []
            for u,v in ((0,0),(1,0),(1,1),(0,1)):
                key = list(c)
                key[axis] += int(step>0)
                key[(axis+1)%3] += u
                key[(axis+2)%3] += v
                face.append(vertex(tuple(key)))
            faces.append(face)
    r.swap(o,mesh(points,faces))
    dressed(o,.0007)
    def liner(p,n):
        x,y,z = pauldron.world(p)
        return (x<1.981 or x>2.589) and abs(y)>.84 and z>14.4-abs(y)*math.tan(math.radians(15))
    r.paint(o,'K.Rubber',liner)


r.as_drawn(265,'Constant gauge half cylinder with working 208 degree snap saddles')
r.as_drawn(266,'Uniform spring strip returning behind the two link backs')
r.as_drawn(697,'Rolled end pressed to the hoop curvature with integral shoes')
for number, make in ((265,half),(266,guard),(697,extension)):
    r.shape(number,make)
r.finish()
