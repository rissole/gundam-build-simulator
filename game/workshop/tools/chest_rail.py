"""The front rail: two equal halves pushed together on the floor stands once the bands have left them, a riser clasped
over each end, then flown in front of the frame, its risers down into both bands. It has no first piece: either half
may go on first. Design: design/torso/chest/parts/skeleton.md, pages 20 and 21."""
import chest_beam

RAIL, NUMBER, PAGE, LAND = "chest_rail", "CH-251", "railbuild", "railland"
BED, TASK = "chest_rail_bed", "front_rail"
# Its frame is the rail's middle, not a piece's (chest-parts.json's own frame); a half's height over its underside.
MIDDLE, UNDER = [0, 15.04, -1.04], .08
VIEW = ([.5, .8, 1], [0, 1, 0])
PAGES = [("Front rail", [2, 2], "Push a rail half in from each end of the floor stands with the floor hoist and screw them together.", VIEW),
         ("Rail risers", [2, 4], "Slide a riser over each end of the rail and screw it down.", VIEW)]
# On top, beside each riser, in its own frame.
POINTS = {"rail_left": [-1.34, .08, 0], "rail_right": [1.34, .08, 0]}
# Every head is sunk: aimed at in the mouth of its bore, on the top face.
AIMS = {"h-16120": [0, .055, 0], "H-16120__CH001": [0, .025, 0], "H-16120__CH002": [0, .025, 0]}
WHOLE = dict(root=f"{NUMBER}__001", frame=MIDDLE, title="Front rail", over=TASK, land=LAND, rack="", bed=BED, task="", name="front rail", short="rail")
# Solids as [x0, x1, y0, y1, z0, z1] in a piece's own frame. A half's tongue lies over the other's, its outer end is
# thinner; a riser is a clasp round that, with a tongue below for the band.
HALF = [[-.55, .72, -.08, .08, -.08, .08], [-.8525, -.55, .001, .08, -.08, .08], [.72, .8525, -.06, .06, -.08, .08]]
RISER = [[-.085, .085, .162, .1815, -.08, .08], [-.085, .085, -.087, .041, -.08, .08], [-.024, .054, -.1815, -.087, -.039, .039]]
SOLIDS = {"ch-251": HALF, "ch-252-r": RISER}


def build(chest, ride):
    return chest_beam.on_stands(chest, ride, dict(id=RAIL, root="", title=WHOLE["title"], pages=PAGES, pieces=chest_beam.pieces(chest, PAGE), first=chest_beam.RAISE, aims=AIMS))


def cranes(place, seat):
    """Its one flight: from the stands, whose middle is `place`, onto the chest."""
    return [dict(task=TASK, title=WHOLE["title"], load_uid=RAIL, owner="chest_base", slot=RAIL, secured=TASK + "_set", support=BED, payload="assembly", source="chest_stands",
                 position=[place[0], round(chest_beam.PADS + UNDER, 4), place[2]], rotation=[0, 0, 0], seat=seat, seat_rotation=[0, 0, 0], points=POINTS)]
