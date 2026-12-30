"""Turn the winding cradle's aluminium drift in the roll drive frame."""
import math


def model():
    # Axial section from spigot tip to knob. Coordinates in millimetres.
    profile = [(17.95, 1580), (17.95, 1544), (39.5, 1544),
               (39.5, 1140), (25, 1140), (25, 1100)]
    n = 48
    points = []
    faces = []
    for radius, t in profile:
        start = len(points)
        for j in range(n):
            a = math.tau*j/n
            points.append([round(.330+radius*.001*math.cos(a), 7), -t*.001,
                           round(-radius*.001*math.sin(a), 7)])
            if start:
                i, k = start+j, start+(j+1) % n
                faces.extend([[i-n, i, k], [i-n, k, k-n]])
    for j in range(1, n-1):
        faces.extend([[0, j, j+1], [start, start+j+1, start+j]])
    return dict(uid="centre_plug", name="Centre plug", finish="steel", page=14,
                moving=False, centre=[.330, -1.120, 0], way=[[0, .45, 0]],
                points=points, faces=faces)
