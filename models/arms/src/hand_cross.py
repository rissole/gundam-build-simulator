"""Screen thumb poses on the closed hand. Run python3 -B models/arms/src/hand_cross.py.

Uses drawing solids. A candidate still needs a checked approach and mesh sweep.
"""
from collections import Counter
from itertools import product
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "design/arms/parts"))
import finger
import kit
import palm
import thumb


def screen():
    fingers = [finger.sub(abs(y) > .3, y) for y in finger.ROW[2:]]
    blocked = [q for s in fingers for _, q in finger.body(s, finger.FIST)]
    blocked.extend(q for p in palm.SUB.pieces for q in p.placed)
    # Halfway between the first two finger centres. Track the centre
    # of the rubber face slab on the last pad, excluding its studs.
    boundary = sum(finger.ROW[2:])/2
    depth, stations = finger.PADS[3]
    centre = (thumb.X0+depth+.0125, thumb.Y0,
              -thumb.T0-thumb.D-thumb.L1-stations[-1]-.030)
    count, candidates = Counter(), []
    for angles in product(*(range(0, n+1, 5) for n in thumb.RANGE.values())):
        count["sampled"] += 1
        rot, off = thumb.pose(angles)[3]
        if kit._mv(rot, centre)[1]+off[1] > boundary:
            continue
        count["crossing"] += 1
        moving = [q for g,q in thumb.body(angles) if g]
        if min(q.lo[0] for q in moving) < -.700:
            count["over reach"] += 1
        elif any(kit.meet(q, other, budget=350) for q in reversed(moving) for other in blocked):
            count["contact"] += 1
        else:
            candidates.append(angles)
    return count, candidates


if __name__ == "__main__":
    counts, poses = screen()
    print(dict(counts), len(poses), "candidates", poses[:8])
