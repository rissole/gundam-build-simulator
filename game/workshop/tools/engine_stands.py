"""The engines' stands at the south end of the hall (models/rigs/engine-stands): the service bed with
the axle block as its end piece, and the engine cart beside it, each on a plate that comes up out of
the floor (scripts/pit_stand.gd). And the rack the crane takes the thrust frame's plates from
(models/rigs/engine-racks)."""
import json
from math import cos, radians, sin

from workshop_zones import ASSETS

ORIGIN = [1.60, 0, 18.50]
# In the bed's frame. The block is one with it, so its place is this one number.
BLOCK = [-1.765, 0, 2.34]
SHOULDERS = [-1.035, -.345, .345, 1.035]
SHOULDER = .580
# A chamber stands on its four shoes upside down, its axes (P, HANGS - A, Q) in the bed's frame.
HANGS = .800
# The engine's axis over the shoulders.
AXLE_TOP = .870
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
    return [rounded(box) for box in boxes]


def block():
    """What the axles stand on: only up to the pockets' floor, their tongues go 29 mm down into it."""
    x, _, z = BLOCK
    return [rounded([x-1.375, x+1.375, .39, SHOULDER-.032, z-.207, z+.207])]


def bed():
    x, _, z = ORIGIN
    return dict(origin=ORIGIN, block=BLOCK, holes=[rounded([x+a, x+b, z+c, z+d]) for a, b, c, d in HOLES], stroke=STROKE,
                lids=LIDS, solids=solids(), rests=block(),
                shoulders=[rounded([x+BLOCK[0]+s, SHOULDER, z+BLOCK[2]]) for s in SHOULDERS])


CART = [-.65, 0, 18.50]
# An engine stands on it upside down: its axes are (P, AXLES - A, Q) in the cart's frame.
AXLES = .640
CART_HOLE = [-.71, .71, -.71, .71]
CART_STROKE = 1.50
CART_LIDS = [[0, 0, -.72], [0, 0, .72]]
# The flange lies on four pads; two pins come up into its dowel holes.
PADS = [(x, z) for x in (-.5, .5) for z in (-.27, .17)]
PAD, PAD_TOP = .055, .450
CHASSIS = [[-.70, .70, .04, .29, -.70, .70], [-.70, -.36, .29, .42, -.33, .23], [.36, .70, .29, .42, -.33, .23]]

# The mallet stands on its face on the chassis, beside the frame.
MALLET = [.53, .29, .40]

# Clear the roof skid at z 34.20 even on the lowest tier.
RACK = [-3.60, 0, 33.42]
# The plates lie on it as they go on the cart, a quarter turn round, their datum this high (the
# drawing's own height is its A).
TIERS = {"BP-201__001": .646, "BP-212__001": .002, "BP-201__002": .410, "BP-212__002": -.234}
# What stands there, in the rack's own frame (a quarter turn round): its foot as one low step, its posts.
RACK_SOLIDS = [[-.85, .85, 0, .05, -.60, .60], *[[x-.042, x+.042, .05, .481, z-.042, z+.042] for x in (-.755, .755) for z in (-.20, .20)]]


def cart():
    x, _, z = CART
    a, b, c, d = CART_HOLE
    return dict(origin=CART, holes=[rounded([x+a, x+b, z+c, z+d])], stroke=CART_STROKE, lids=CART_LIDS, solids=[rounded(box) for box in CHASSIS],
                mallet=MALLET, pads=[rounded([px-PAD, px+PAD, CHASSIS[1][3], PAD_TOP, pz-PAD, pz+PAD]) for px, pz in PADS])


# The shelves for what is carried in both hands: X of a bay's middle, the shelf's two levels, the
# pieces' datum over each and its Z, all in the rack's frame. The first engine's on the upper one.
# Its back stands against the west wall's kerb, across the aisle from chest rack A; two ties end on
# the face of the wall column there.
HAND = dict(origin=[-13.40, 0, 31.33], turn=90, front=.34,
            solids=[[-2.49, 2.49, 0, 1.72, -.34, .34], [2.46, 2.67, .775, .825, -.32, -.26], [2.46, 2.67, 1.245, 1.295, -.32, -.26],
                    [2.666, 2.68, .755, .845, -.447, .247], [2.666, 2.68, 1.225, 1.315, -.447, .247]])
SHELVES = (1.15, .46)
# Its outside faces this way in the drawing; turned to the shelf's front.
HALF = -30
BAYS = {"BP-208": [(-1.715, .165, -.260, 0)], "BP-209": [(-.315, .165, .425, 0)],
        # Half a barrel stands on its rim, its back to the front.
        "BP-231": [(.95, .2874, 0, HALF), (1.95, .2874, 0, HALF)]}


# As they stand there, on their edge.
SIZES = {"BP-208": [1.264, .505, .171], "BP-209": [1.281, .505, .290], "BP-231": [.880, .570, .452]}


def hand_rack():
    drawn = json.loads((ASSETS/"boosters/rest/booster-rest.json").read_text())["sources"]
    places = []
    for number, bays in BAYS.items():
        # Upside down, as on the cart.
        px, py, pz = drawn[number+"__001"]["position"]
        seats = [dict(at=rounded([x+cos(radians(yaw))*px-sin(radians(yaw))*pz, level+up-py, z-sin(radians(yaw))*px-cos(radians(yaw))*pz]),
                      turn=[180, yaw, 0]) for level in SHELVES for x, up, z, yaw in bays]
        # Its card hangs from the upper shelf, under the piece.
        places.append(dict(kind=number.lower(), number=number, seats=seats, size=SIZES[number], card=rounded([bays[0][0], SHELVES[0]-.10, .222])))
    return dict(HAND, places=places)


def rack():
    return dict(origin=RACK, solids=RACK_SOLIDS)


def on_cart(position):
    """Where the cart holds what the drawing has at `position` (models' axes), and how it is turned."""
    x, y, z = position
    return rounded([CART[0]+x, AXLES-y, CART[2]-z]), [180, 0, 0]


def on_bed(position):
    """The same for the service bed."""
    x, y, z = position
    return rounded([ORIGIN[0]+x, HANGS-y, ORIGIN[2]-z]), [180, 0, 0]


def on_rack(uid, position):
    x, y, z = position
    return rounded([RACK[0]-z, TIERS[uid]-y, RACK[2]-x]), [180, 90, 0]
