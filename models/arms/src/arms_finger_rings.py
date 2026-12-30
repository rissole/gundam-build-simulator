"""Soft grommet and thin stamped crank retainer."""
import sys
sys.dont_write_bytecode = True
sys.path.insert(0, 'models/arms/src')
from arms import *
from arms_finger_fittings import turn


def build_rings():
    run = Run('arms_finger_rings')
    turn(run, 549, 2, (84,185), [(-7400,6.35), (-7400,9), (-7397,11),
                                 (-7373,11), (-7370,9), (-7370,6.35)], 16, True)
    turn(run, 567, 0, (140,-7592), [(151,8), (151,13), (151.8,13),
                                    (152.2,12.6), (152.2,8)], 20, True)
    run.as_drawn(549, 'full press surface, rolled edges at the lead entry and exit')
    run.as_drawn(567, 'continuous thin ring, exact groove width and one bore')
    return run


if __name__ == '__main__':
    build_rings().finish(sheet=False)
