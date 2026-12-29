"""The engines' stands at the south end of the hall (models/rigs/engine-stands): the service bed with
the axle block as its end piece, on a plate that comes up out of the floor (scripts/engine_bed.gd)."""

ORIGIN = [1.60, 0, 18.50]
# In the bed's frame. The block is one with it, so its place is this one number.
BLOCK = [-1.765, 0, 2.34]
SHOULDERS = [-1.035, -.345, .345, 1.035]
SHOULDER = .580
HOLES = [[-.86, .86, -.74, 1.95], [-3.18, .86, 1.95, 2.65]]
STROKE = 2.82
# How far each lid goes under the floor, the bed's then the block's.
LIDS = [[0, 0, -2.72], [0, 0, .73]]


def rounded(values):
    return [round(v, 4) for v in values]


def solids():
    """x0, x1, y0, y1, z0, z1 of what stands up. The foot plates are 40 mm, no step to stumble on."""
    boxes = []
    for x in (-.643, .643):
        boxes += [[x-.16, x+.16, .04, .10, 1.612, 1.888], [x-.078, x+.078, .10, 2.62, 1.66, 1.84],
                  [x-.044, x+.044, 2.61, 2.712, -.695, 1.84]]
    x, _, z = BLOCK
    for s in SHOULDERS:
        boxes += [[x+s-.163, x+s+.163, .04, .39, z-.21, z+.21]]
    # Only up to the pockets' floor: an axle's tongue goes 29 mm down into the block.
    boxes.append([x-1.375, x+1.375, .39, SHOULDER-.032, z-.207, z+.207])
    return [rounded(box) for box in boxes]


def bed():
    x, _, z = ORIGIN
    return dict(origin=ORIGIN, block=BLOCK, holes=[rounded([x+a, x+b, z+c, z+d]) for a, b, c, d in HOLES], stroke=STROKE,
                lids=LIDS, solids=solids(),
                shoulders=[rounded([x+BLOCK[0]+s, SHOULDER, z+BLOCK[2]]) for s in SHOULDERS])
