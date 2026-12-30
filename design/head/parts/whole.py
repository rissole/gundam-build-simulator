#!/usr/bin/env python3
"""The head's armour together: pictures, its outline against the approved one, and the three questions of the trip.
    python3 -B design/head/parts/whole.py          reach, swing and crane numbers
    python3 -B design/head/parts/whole.py draw     also whole-front.jpg, whole-quarter.jpg, whole-rear.jpg, whole-open.jpg"""
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import kit
from kit import Piece, rod
import bowl, crest, face, guards
# Drawing proxies only. The camera, its lamp and the frame have separate future briefs.
extra = [
    Piece("HD-OPTIC", "Lens", "x", [rod((face.EYE[0], .567, face.EYE[1]), (0,1,0), .004,.075,m=32)],
          "", "", "", mirror="x", mat="glass"),
    Piece("HD-EYE", "Camera", "x", [rod((face.EYE[0], .571, face.EYE[1]), (0,1,0), .004,.028,m=32)],
          "", "", "", mirror="x", mat="yellow"),
    Piece("HD-IN", "Dark inside", "x", [rod((0,-.21,15.61),(0,0,1),1.23,.72,m=16)],
          "", "", "", mat="rubber"),
    Piece("HD-COL", "Collar", "x", [rod((0,0,15.42),(0,0,1),.2,1.05,m=16)],
          "", "", "", mat="dark")]
def turned_piece(p, T):
    import copy; q = copy.copy(p); q.placed = [z.moved(T) for z in p.placed]; return q
ALL = guards.pieces+bowl.pieces+crest.pieces+extra
def opened(deg, mask=None):
    """The face with the faceplate `deg` open and the mask `mask` open (left out: the same)."""
    T = lambda d: face.swing(1-d/face.OPEN); return [turned_piece(p, T(deg if p.pn in face.FACE_SET or mask is None else mask)) for p in face.pieces]
def cross_check():
    """Test each constituent solid with its parent holes, including mirrored hardware."""
    import itertools
    def solids(module, parts):
        for p in parts:
            for i, q in enumerate(p.placed):
                for j, shape in enumerate(p.add):
                    single = Piece(p.pn, p.name, p.page, [shape], "", "", "", cut=p.cut)
                    yield f"{module}.{p.pn}[{i},{j}]", kit.Placed(single, q.off, q.rot)
    issues = []
    for angle in (0, face.OPEN):
        groups = [list(solids(m.__name__, m.pieces)) for m in (guards, bowl, crest)]
        groups.append(list(solids("face", opened(angle))))
        count = 0
        for left, right in itertools.combinations(groups, 2):
            for (a, x), (b, y) in itertools.product(left, right):
                count += 1
                depth = kit.meet(x, y)
                if depth:
                    issues.append(f"{angle} deg {a} cuts {b} by at least {1000*depth:.2f} mm")
        print(f"{angle} deg: {count} cross-file solid pairs")
    if issues:
        raise SystemExit("\n".join(issues))

if __name__ == "__main__":
    cross_check()
    if "draw" in sys.argv:
        import studio
        studio.draw(ALL+face.pieces, ALL+opened(face.OPEN))

# 1. From a front rope, eye to the neck's four screws, and the wrench's way: nothing but the bridge (its underside here) and the hub in between.
SEAT, BRIDGE, HUB = 15.560, 16.140, (.22, 15.62)
def clear(eye, x, y):
    t = lambda Y: (Y-eye[1])/(y-eye[1]); z = lambda Y: eye[2]+(SEAT-eye[2])*t(Y)
    under = min(BRIDGE-z(Y) for Y in (.55, .10)); collar = z(.90)-15.62; a = math.dist((0, 0), (x, y)); d = abs(x*(eye[1]-y)-(eye[0]-x)*y*-1 if 0 else (eye[0]*y-x*eye[1]))/math.dist((eye[0], eye[1]), (x, y))
    over = z(0)-HUB[1]; return under, collar, d-HUB[0], over, math.dist(eye, (x, y, SEAT))
if __name__ == "__main__":
    for n, S in (("faceplate", face.FACE_SET), ("mask", face.MASK_SET)):
        P = [q for p in opened(face.OPEN) if p.pn in S for z in p.placed for q in (z.lo, z.hi)]; print(f"{n} open {face.OPEN} deg: X {min(q[0] for q in P):.2f}..{max(q[0] for q in P):.2f}, Y to {max(q[1] for q in P):.2f}, Z {min(q[2] for q in P):.2f}..{max(q[2] for q in P):.2f}")
    for ex in (-1.10, -.40):                              # the rope for the face, and the nearer middle rope; screw heads low on the seat, or raised on tubes to Z15.80
        for seat in (15.584, 15.824):
            SEAT = seat
            for x, y in ((.27, .27), (-.27, .27), (.27, -.27), (-.27, -.27)):
                u, c, h, o, d = clear((ex, 1.25, 16.10), x, y); print(f"eye X{ex} Z16.10 to a head at ({x}, {y}, {seat}): under the bridge {u:+.2f}, over the collar {c:+.2f}, past the hub {h:+.2f} or over it {o:+.2f}, {d:.2f} m")
