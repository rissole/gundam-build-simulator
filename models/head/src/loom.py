"""Continuous cable jackets through the drawing's centres, in metres."""
import math
from mathutils import Vector


def jacket(points, radius, sides):
    # Parallel transport keeps the flats aligned through the S bends.
    points = list(map(Vector, points))
    along = [(b-a).normalized() for a,b in zip(points,points[1:])]
    rings = []
    u = along[0].orthogonal().normalized()
    prev = along[0]
    for a,b,p in zip([along[0],*along], [*along,along[-1]], points):
        d = (a+b).normalized()
        u = prev.rotation_difference(d) @ u
        v = d.cross(u)
        row = []
        for i in range(sides):
            angle = math.tau*i/sides
            delta = u*math.cos(angle)+v*math.sin(angle)
            # A mitre through a tight elbow must not flare into a neighbour.
            scale = min(1.08,1/math.sqrt(max(.01,1-delta.dot(a)**2)))
            row.append(tuple(p+delta*(radius*scale)))
        rings.append(row)
        prev = d
    faces = [rings[0][::-1], rings[-1]]
    for row,next_row in zip(rings,rings[1:]):
        for i in range(sides):
            faces.extend([[row[i-1],row[i],next_row[i]],
                          [row[i-1],next_row[i],next_row[i-1]]])
    return 'faces',faces


def sweep(D, piece):
    """Replace a sequence of rods and balls by one skin, retaining terminals."""
    add = [D.solid(g) for g in piece.add]
    result = []
    i = 0
    while i<len(add):
        s = add[i]
        if s[0]!='turn' or len(s[3])!=4 or s[3][0][1]>.013 or s[3][2][1]:
            result.append(s)
            i += 1
            continue
        radius = s[3][0][1]
        path = [s[1]]
        j = i
        while j<len(add):
            t = add[j]
            if (t[0]!='turn' or len(t[3])!=4 or t[3][0][1]!=radius
                    or math.dist(t[1],path[-1])>1e-6):
                break
            path.append(tuple(a+t[3][1][0]*d for a,d in zip(t[1],t[2])))
            j += 1
        # kit.pipe emits one ball per bend following the straight lengths.
        bends = j-i-1
        balls = add[j:j+bends]
        if bends<1 or len(balls)!=bends or any(
                t[0]!='turn' or len(t[3])<10 or math.dist(t[1],c)>1e-6
                for t,c in zip(balls,path[1:-1])):
            result.append(s)
            i += 1
            continue
        if len(path)>14 and radius<.003:
            # Keep sharp elbows and the approach to each terminal.
            path = [p for idx,p in enumerate(path)
                    if idx%2==0 or idx==len(path)-1 or
                    math.dist(p,tuple((a+b)/2 for a,b in zip(path[idx-1],path[idx+1])))>.00032]
        result.append(jacket(path,radius,10 if radius>.005 else 6))
        i = j+bends
    return result
