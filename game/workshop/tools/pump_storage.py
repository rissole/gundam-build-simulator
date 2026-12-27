"""Two booster pumps. The two shared screw sizes stay in the hardware bank."""
import core_storage


def bp(*numbers):
    return ['BP-%d' % n if n else None for n in numbers]


# West side faces east. Each row here takes one column, nearest the door first.
WEST = [
    ('k', bp(101, 103, 104, 107, 117, 124)),
    ('s', bp(106, 123, 129)),
    ('T', bp(108)),
    ('m', bp(102, 105, 109, 110, 111, 112, 113, 114, 132,
             115, 116, 118, 119, 120, 121, 122, 131) + [None]*6),
    ('k', bp(125, 126, 127, 128, 130, None)),
]
# Keep the first cabinet for pocket hardware. Turning out with a large
# seal at the first bay can clip the pallet at the right foot store.
EAST = [('m', [None]*23),
        ('m', ['D-08020', 'B-30062', 'R-62', 'OR-072', 'H-08100', 'OR-098']
         + [None]*15 + ['OR-218', None])]
AISLE = dict(id='booster_engines', n=8, cx=18.275, x0=16.85, x1=19.70, width=2.85)
BAYS = WEST + EAST
STOCK = [pn for _, places in BAYS for pn in places if pn]
RUN = dict(id=AISLE["id"], title="Boosters", codes="BP", colour=core_storage.COLOUR,
           west=WEST, east=EAST)
