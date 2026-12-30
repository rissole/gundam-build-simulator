"""The two top bands: each a build of its own on the floor stands (chest_beam.py on_stands), side by side across both,
two lugs screwed on while their screws are waist-high, then flown over the band floors onto the ribs.
Design: design/torso/chest/parts/skeleton.md, pages 16 and 17."""
import chest_beam

PAGE, LAND = "bands", "bandpins"
FIRST = "Top band first"
# Along the stands' long way, their middles this far to either side of it; and their undersides under their own middle.
APART, UNDER = .18, .055
VIEW = ([.6, .8, 1], [0, 1, 0])
# On its two chords, between the lugs, in the band's own frame.
POINTS = {"band_front": [0, .047, .305], "band_rear": [0, .047, -.335]}
NAMES = dict(name="top band", short="band")


def _band(side, nth, x):
    ident, number = f"chest_band_{side}", f"CH-241-{side.upper()}"
    return dict(id=ident, root=f"{number}__001", number=number, title=f"{nth} top band", **NAMES, first=FIRST, x=x,
                rack=f"chest_band_rack_{side}", bed=f"chest_band_bed_{side}", task=f"band_rack_{side}", over=f"band_{side}",
                pages=[(f"{nth} top band", [1, 2, 4], "Crane a top band onto the raised floor stands. Set two lugs on it and screw them down.", VIEW)])


BANDS = [_band("r", "First", 1), _band("l", "Second", -1)]
# Solids as [x0, x1, y0, y1, z0, z1] in a piece's own frame: an open box over rib head and rib cap, 2 mm clear of both.
# In the wall towards the cockpit, a slot for each bracket's tongue.
SLOTS = [[-.565, -.445], [.735, .855]]
# In the roof, over the rib head, the hole for the front rail's riser.
HOLE = [-.071, .011, -.936, -.854]
WALL = [[-.965, SLOTS[0][0]], [SLOTS[0][1], SLOTS[1][0]], [SLOTS[1][1], .965]]
BAND = [[-.13, .13, .03, .055, -.965, HOLE[2]], [-.13, HOLE[0], .03, .055, HOLE[2], HOLE[3]], [HOLE[1], .13, .03, .055, HOLE[2], HOLE[3]], [-.13, .13, .03, .055, HOLE[3], .965],
        [.107, .13, -.053, .03, -.965, .965], [-.13, .13, -.053, .03, -.965, -.942], [-.13, .13, -.053, .03, .942, .965],
        [-.13, -.107, -.053, -.026, -.965, .965], [-.13, -.107, .015, .03, -.965, .965], *[[-.13, -.107, -.026, .015, a, b] for a, b in WALL]]
LUG = [[-.08, 0, -.133, .135, -.09, .09], [0, .08, -.133, -.119, -.09, .09]]
SOLIDS = {"ch-241-r": BAND, "ch-241-l": [[-b[1], -b[0], *b[2:]] for b in BAND], "ch-242": LUG}


def pieces(chest, band):
    """A band's own: the piece itself, its lugs, their screws."""
    return [uid for uid in chest_beam.pieces(chest, PAGE) if chest["sources"][uid]["position"][0] * band["x"] > 0]


def builds(chest, ride):
    return {band["id"]: chest_beam.on_stands(chest, ride, dict(band, pieces=pieces(chest, band))) for band in BANDS}


CLEAR = [-3.4, 11.36]


def cranes(lies, place, seat):
    """Both flights of each band: `lies` its number's place in the rack, `place` the stands' middle, `seat` its place on the chest."""
    out = {}
    for band in BANDS:
        at, turn = lies(band["number"])[0]
        on = [place[0], round(chest_beam.PADS + UNDER, 4), round(place[2] + APART * band["x"], 4)]
        common = dict(load_uid=band["id"], points=POINTS, payload="assembly")
        out[band["id"]] = [
            dict(common, task=band["task"], title=band["title"], owner=band["id"], slot="", secured="", support=band["rack"], position=at, rotation=[0, turn, 0],
                 seat=on, seat_rotation=[0, 90, 0], receiver="chest_stands", receiver_support=band["bed"]),
            dict(common, task=band["over"], title=band["title"], owner="chest_base", slot=band["id"], secured=band["over"] + "_set", support=band["bed"], position=on, rotation=[0, 90, 0],
                 seat=seat(band["root"]), seat_rotation=[0, 0, 0], source="chest_stands")]
    # The platform would stand where the hoist comes with the brackets next.
    out[BANDS[1]["id"]][1]["clear"] = CLEAR
    return out
