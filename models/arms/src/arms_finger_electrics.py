"""Sealed electrics on the third drive and the whole lead."""
import sys
sys.dont_write_bytecode = True
sys.path.insert(0, 'models/arms/src')
from arms import *
from arms_finger_fittings import turn


def motor(run):
    o = turn(run, 544, 0, (140,-7654),
             [(30,26), (38,28), (64,28), (120,28),
              (120,15), (136,15), (136,5), (152,5)],
             [8,16,16,16,12,12,8,8], socket=True)
    # Two opposed locking lands on the neck. The drawing gives a smooth
    # Ø30 pilot in a Ø30.4 hole, so the lands stay within the pilot.
    for v in o.data.vertices:
        p = v.co + o.location
        if abs(math.hypot(p.y-.14, p.z+7.654)-.015) < .00001 and abs(p.y-.14) < .0149:
            v.co.y -= (p.y-.14)*.005
            v.co.z -= (p.z+7.654)*.005
    o.data.update()
    run.paint(o, 'K.Steel', lambda p,n: p.x > .13601 or
              (.120 < p.x < .136 and abs(n.y) > .94))
    run.paint(o, 'K.Copper', lambda p,n: .038 < p.x < .064 and p.y < .167 and abs(n.x) < .1)
    run.paint(o, 'K.Rubber', lambda p,n: p.x < .031 or p.y > .17)


def cable(run, number, y, shortening):
    sockets = (6734, 7254-shortening, 7654-shortening)
    line = [(-6400,5), (-6401,6)]
    for t in sockets:
        line.extend([(14-t,6), (14-t,8), (12-t,9.5), (8-t,9.5),
                     (-8-t,9.5), (-12-t,9.5), (-14-t,8), (-14-t,6)])
    # The final sleeve ends at the end of the lead.
    o = turn(run, number, 2, (84,y), line[:-1], 12)
    run.paint(o, 'K.Ochre', lambda p,n: math.hypot(p.x-.084,p.y-y*.001) < .0061)
    run.paint(o, 'K.Copper', lambda p,n: any(8 < abs(1000*p.z+t) < 12
                                               for t in sockets))


def build_electrics():
    run = Run('arms_finger_electrics')
    sensor = turn(run, 543, 0, (108,-7592), [(100,6.5), (108,9.5), (118,9.5),
                                           (119.5,8.1), (119.5,7.9), (133.5,7.9), (135,6.4)], [16,16,16,16,12,12,12])
    run.paint(sensor, 'K.Rubber', lambda p,n: p.x < .101)
    motor(run)
    cable(run, 557, 185, 0)
    cable(run, 569, 465, 31.2)
    run.as_drawn(544, 'keep the full motor pilot and socket within the sealed can outline')
    run.as_drawn(569, 'short sheath with sleeves at the outer finger motor sockets')
    run.as_drawn(557, 'straight flexible sheath through three close-fitting grommets')
    return run


if __name__ == '__main__':
    build_electrics().finish(sheet=False)
