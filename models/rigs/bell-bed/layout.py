"""Bell bed in workshop metres. Stations use the inclined contact as origin."""
from math import cos, radians, sin

MOUTH = {"R": (3.769943124, .800003084, 2.085000961),
         "L": (1.080190269, .800082897, 2.085682751)}
ANGLES = {"R": (-100.99120, -6.53847, -2.21096),
          "L": (101.14904, 6.56909, -2.19294)}
BEARINGS = {"R": (30, 140, 240), "L": (40, 150, 300)}
# North and south slide away from the centreline before parking.
PARK = {"N": -.230, "S": .055}
LIFT = .900
SIGN = {"R": 1, "L": -1}
RAIL = {"N": 1.280, "S": 2.900}
HALF = {"N": 1, "S": -1}
CENTRE = {"N": 1.600, "S": 2.800}
BAR_STEP = .620/3
TIE_STEP = .500/3


def axes(side, bearing=0):
    """Columns local radial, bell axis, negative tangent in workshop space."""
    yaw, rake, roll = map(radians, ANGLES[side])

    def turn(deg):
        x, y = cos(radians(deg)), sin(radians(deg))
        p = x*cos(rake)+y*sin(roll)*sin(rake)
        q = y*cos(roll)
        return (p*cos(yaw)-q*sin(yaw), y*sin(roll)*cos(rake)-x*sin(rake),
                -p*sin(yaw)-q*cos(yaw))

    x, z = turn(bearing), turn(bearing-90)
    y = tuple(z[i-2]*x[i-1]-z[i-1]*x[i-2] for i in range(3))
    return x, y, z


def station(side, i):
    bearing = BEARINGS[side][i]
    cols = axes(side, bearing)
    position = tuple(a+.800*b for a, b in zip(MOUTH[side], cols[0]))
    half = "N" if position[2] < 2 else "S"
    fold = -90 if cols[2][2]*HALF[half] > 0 else 90
    # BP-275 has a faceted inner wall. At the two rear bearings the tire
    # contacts a chord centre. At the other four it rests on a vertex.
    contact = .738050 if half == "S" else .738500
    return position, cols, half, fold, contact
