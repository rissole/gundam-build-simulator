"""AR-257. Both nuts bear on the shoulders at |X| 560 mm."""
import sys
sys.path.insert(0,'models/arms/src')
from arms import *

r = Run('arms_axle')


def axle(o):
    # Four V cuts on each end. The bore and the ground bearing surface
    # through the gears and eye are turned in the same operation.
    end = [(.560,.080),(.560,.079)]
    for i in range(1,9):
        end.append((.560+i*.0385/8, .0755 if i%2 else .079))
    end.extend([(.600,.0775),(.600,.0365),(.5985,.035)])
    line = [(-a,b) for a,b in reversed(end)] + end
    r.swap(o,build(('turn',(0,.20,-2.75),(1,0,0),line,32),r.parts[o.name].at))


r.shape(257,axle)
# Read the mesh back at each nut. Both ends must present five full
# crests, four 3.5 mm deep valleys and a square journal shoulder.
vertices = points(r[257].data) + r.parts['AR-257'].at
for sign in (-1,1):
    stations = {}
    for x,y,z in vertices:
        if sign*x < .55999:
            continue
        station = round(sign*x*1000,4)
        radius = round(((y-.2)**2+(z+2.75)**2)**.5*1000,3)
        stations.setdefault(station,[]).append(radius)
    for i in range(9):
        x = 560+i*38.5/8
        assert stations[x].count(75.5 if i%2 else 79) == 32, (sign,x,stations)
    assert stations[560].count(80) == stations[598.5].count(35) == 32
    print('AR-257 end',sign,'four 3.5 mm turns, R80 shoulder, R35 bore')
r.finish()
