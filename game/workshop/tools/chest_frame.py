"""The chest's skeleton, grown on the lowered base from the ribs up: what author_chest_build.py needs to know of
its pages, crane loads and solids. Design: design/torso/chest/parts/skeleton.md.

Pages as in author_chest_build.py PAGES. The player stands on the chest's own floor, level with the hall's; what the
hoist and the trolley bring comes from outside, past the pit's edge."""
SUB = "skeleton"
RIGHT, REAR, UP = [1, .7, .9], [.4, .6, 1], [0, 1, 0]
PAGES = {
    "feet": [("Rib feet", [4, 4], "Lower a rib foot over each corner with the floor hoist, then drive a pin through it.", RIGHT, UP)],
    "header": [("First header half", [1, 2, 2, 2], "Crane the first half of the spine's header behind the rear feet and screw it down.", REAR, UP),
               ("Second header half", [1, 2, 2, 2], "Crane the second half against the first and screw it down.", REAR, UP)],
    "lower": [("Leaning ribs", [4, 4], "Slide a rib channel onto each foot from the parts trolley and pin it.", RIGHT, UP)],
    "knees": [("Rib knees", [4, 8], "Lower a knee into each channel with the floor hoist and screw it on.", RIGHT, UP)],
    "forks": [("First rear fork", [1, 1], "Crane the first fork onto the knee behind and pin it.", REAR, UP),
              ("Second rear fork", [1, 1], "Crane the second fork onto the other knee behind and pin it.", REAR, UP)],
    "foot": [("Spine foot", [1, 8, 8], "Crane the spine foot into the header and screw it from both sides.", REAR, UP)],
    "column": [("First column side", [1, 2], "Slide the first side of the spine onto its foot and push both rungs into it.", REAR, UP),
               ("Column head", [1, 6], "Lower the spine's head into the side with the floor hoist. Secure the head and both rungs.", REAR, UP),
               ("Second column side", [1, 6], "Slide the second side of the spine against the rungs and screw it on.", REAR, UP)],
    # The beam itself is built on the floor stands (chest_beam.py) and is one load.
    "land": [("Beam on top", [1], "Crane the finished beam onto the rear forks and the spine.", REAR, UP)],
    "wedges": [("Beam wedges", [2], "Drive a wedge through each tongue of the spine from behind.", REAR, UP)],
    "caps": [("Rib caps", [2, 6], "Set a cap on each rear fork and screw it through from the front.", [1, .7, -.8], UP)],
    "front": [("First front rib", [1, 1, 1, 2], "Crane the first front rib onto its knee and pin it, then screw a head on top.", [1, .7, -.8], UP),
              ("Second front rib", [1, 1, 1, 2], "Crane the second front rib onto its knee and pin it, then screw a head on top.", [-1, .7, -.8], UP)],
    "back": [("First back plate", [1, 6], "Push a back plate against the beam with the floor hoist and screw it on.", REAR, UP),
             ("Second back plate", [1, 6], "Push the second back plate against the beam and screw it on.", REAR, UP)],
    "rails": [("First backpack rail", [1, 4, 4], "Hang a rail over the beam with the floor hoist and bolt it down.", REAR, UP),
              ("Second backpack rail", [1, 4, 4], "Hang the second rail over the beam and bolt it down.", REAR, UP)],
    "floors": [("First band floor", [1], "Crane the first band floor from rib to rib.", RIGHT, UP),
               ("Second band floor", [1], "Crane the second band floor onto the other side.", [-1, .7, .9], UP)],
    # The bands are built on the floor stands (chest_bands.py), a load each.
    "bandpins": [("First band on", [1, 1], "Crane the first top band over its floor and drive the pin in behind it.", RIGHT, UP),
                 ("Second band on", [1, 1], "Crane the second top band over its floor and drive the pin in behind it.", [-1, .7, .9], UP)],
    "brackets": [("Front brackets", [1, 2, 1, 2], "Swing a lifting bracket into each band from the front with the floor hoist, then screw it from below.", [.5, .8, -1], UP),
                 ("Rear brackets", [1, 2, 1, 2], "Swing the other two lifting brackets in from behind and screw them from below.", [.5, .8, 1], UP)],
    # The rail is built on the floor stands (chest_rail.py).
    "railland": [("Rail on", [1, 2], "Crane the front rail onto both bands and drive its pins.", [.5, .7, -1], UP)],
    "ribcovers": [("Rib covers", [4, 8], "Hold a cover to each leaning rib from outside and screw it on.", RIGHT, UP)],
    "blocks": [("Rail blocks", [6, 6], "Push three blocks into each backpack rail from behind and pin them from the side.", REAR, UP)],
    "pads": [("Rail covers", [2, 2], "Slide a cover over each backpack rail from the parts trolley and screw it on in the middle.", REAR, UP),
             ("Lower pads", [2, 2, 4], "Set a key into each rail cover, hang a lower pad on it and screw it through.", REAR, UP),
             ("Upper pads", [2, 2, 4], "Set the other two keys. Push an upper pad onto each with the floor hoist and screw it through.", REAR, UP)],
    "posts": [(f"{nth} lifting post", [1, 1, 1, 1], f"Crane the {nth.lower()} lifting post into its bracket and screw it down. Then secure it from below: washer, nut, split pin.", view, UP)
              for nth, view in (("First", [.5, .8, -1]), ("Second", [-.5, .8, -1]), ("Third", [.5, .8, 1]), ("Fourth", [-.5, .8, 1]))],
    "lids": [("Column plates", [2, 4], "Slide a plate against the spine's column from behind and from the front, and screw them on.", REAR, UP),
             ("Header lids", [2, 4], "Lay a lid on the header at each side of the column and screw it down.", REAR, UP)],
}
# A page split by height: what goes on low before what goes on high, whatever the pieces are.
LEVELS = {"pads": lambda uid, y: 0 if uid[:6] == "CH-233" or uid[:7] == "H-16050" else 1 if y < 13.5 else 2}
# What a post is wound down by: how far over its seat the crane lets it go (its stem's end in the bore, its smooth
# collar round the stem), in how many turns, and how high over its middle and how thick it is where it is taken hold of.
WOUND = {"ch-261": dict(rise=.16, turns=5, at=[.02, .34], radius=.08)}
# A pull on nothing: the real cable goes through later (skeleton.md, page 18).
LEFT_OUT = ["cable"]
# A page with a piece in each corner of the chest: the front first, the right one before the left.
CORNERS = ["brackets", "posts"]
# The hoist can't stand where such a piece comes out: from where, in the chest's frame.
STOOD = {"ch-243": lambda at: [0, 0, 1 if at[2] > 0 else -1]}
# Pages whose two loads each have their own screws: the right one's pieces first.
SIDED = ["header", "forks", "front", "back", "rails", "floors", "bandpins"]
# Stage -> (title, its last page, the milestone that page reaches).
STAGES = {"chest_ribs": ("Ribs and spine", "column", "ribbed"), "chest_beam": ("Shoulder beam", "rails", "beamed"),
          "chest_frame": ("Top frame", "railland", "framed"), "chest_covers": ("Covers and posts", "lids", "closed")}
CRANES = {"header_1": ("CH-202__001", "First header half", "chest_header_rack_1"),
          "header_2": ("CH-202__002", "Second header half", "chest_header_rack_2"),
          "rear_fork_1": ("CH-205-R__001", "First rear fork", "chest_fork_rack_1"),
          "rear_fork_2": ("CH-205-L__001", "Second rear fork", "chest_fork_rack_2"),
          "spine_foot": ("CH-211__001", "Spine foot", "chest_foot_rack"),
          "front_rib_1": ("CH-206-R__001", "First front rib", "chest_post_rack_1"),
          "front_rib_2": ("CH-206-L__001", "Second front rib", "chest_post_rack_2"),
          # One lies on the other in the rack.
          "band_floor_1": ("CH-244__001", "First band floor", "chest_band_floor_rack_1"),
          "band_floor_2": ("CH-244__002", "Second band floor", "chest_band_floor_rack_2"),
          **{f"post_{n}": (f"CH-261__00{n}", f"{nth} lifting post", f"chest_lifting_post_rack_{n}") for n, nth in enumerate(("First", "Second", "Third", "Fourth"), 1)}}
# The empty hook would hang where the spine goes up next: the rider flies it off to here (x, z in the hall) before the screws.
CLEARED = {"spine_foot": [-3.4, 11.36]}
# The magnets' places, on the final models (eyes.csv; design/torso/chest/parts/eyes_on_models.py).
POINTS = {"CH-202": {"header_near": [-.26, -.093, 0], "header_far": [.34, -.093, 0]},
          "CH-205-R": {"fork_step": [-.07, -.05, 0], "fork_seat": [.06, -.13, 0]},
          "CH-205-L": {"fork_step": [.07, -.05, 0], "fork_seat": [-.06, -.13, 0]},
          "CH-211": {"foot_left": [-.145, .18, 0], "foot_right": [.145, .18, 0]},
          "CH-206-R": {"rib_top": [0, .355, 0]}, "CH-206-L": {"rib_top": [0, .355, 0]},
          "CH-244": {"floor_front": [0, .005, .296], "floor_rear": [0, .005, -.304]}, "CH-261": {"post_top": [0, .365, 0]}}
# Copies that go on turned over about their own z, and lie so in the rack: the magnets' places on what is then on top.
OVER = {"CH-244__002": {"floor_front": [0, -.005, .296], "floor_rear": [0, -.005, -.304]}}
# The spine foot goes down into the header's trough, 5 mm clear of its walls.
STRAIGHT = {"CH-211": .6}
# These stand in aisle 6, where the hoist can't get them by the top: the trolley brings them to it.
RELAYED = ["ch-201", "ch-204-r", "ch-204-l", "ch-214", "ch-222", "ch-224", "ch-236", "ch-243", "ch-251"]
# Aimed at where they still show: a drift pin's outer end, a rib head's face towards the chest, over the post it plugs into.
AIMS = {"d-40210": [0, .2, 0], "d-30220": [0, .01, 0], "ch-207-r": [-.10, .075, 0], "ch-207-l": [.10, .075, 0],
        # Its head is sunk in the rib cap, seen from below.
        "h-16100": [0, .022, 0],
        # Its inner end, flush in the band.
        "d-20260": [0, -.012, 0], "d-20240": [0, -.012, 0],
        # Sunk below the pad's face, and in the covers.
        "h-16120": [0, .042, 0], "h-10040": [0, .012, 0],
        # Its plate; the middle of the whole lies in the rail.
        "ch-233": [0, 0, .13]}

# Solids as [x0, x1, y0, y1, z0, z1] in a piece's own frame. A rib leans 0.339 outwards for 1 up: in steps, without the
# spigots, which stand inside the next piece.
RIB_FOOT = [[-.199, .061, -.333, -.16, -.11, .11], [-.139, .121, -.16, .02, -.11, .11], [-.078, .181, .02, .195, -.11, .11]]
RIB_CHANNEL = [[-.16, -.13, -.235, 0, -.11, .11], [-.16, .08, -.235, 0, -.11, -.085], [-.16, .08, -.235, 0, .085, .11],
               [-.08, -.05, 0, .235, -.11, .11], [-.08, .16, 0, .235, -.11, -.085], [-.08, .16, 0, .235, .085, .11]]
RIB_KNEE = [[-.121, .139, -.135, .015, -.11, .11], [-.096, .164, .015, .133, -.11, .11]]
# Open below for the knee's spigot, 1 mm clear of the knee.
REAR_FORK = [[-.13, .13, -.508, -.40, -.11, -.09], [-.13, .13, -.508, -.40, .09, .11], [-.13, -.09, -.508, -.40, -.11, .11], [.09, .13, -.508, -.40, -.11, .11],
             [-.13, .13, -.40, -.13, -.11, .11], [-.13, -.01, -.13, -.05, -.11, .11], [-.13, -.01, -.05, .51, -.11, -.06]]
# A trough with an end wall; its floor lies on the spine heads.
HEADER = [[-.66, .66, -.113, -.088, -.138, .138], [-.66, .66, -.113, .115, -.138, -.116], [-.66, .66, -.113, .115, .116, .138], [.636, .66, -.113, .115, -.138, .138]]
SPINE_FOOT = [[-.25, .25, -.178, .04, -.11, .11], [-.225, .225, .04, .18, -.11, .11]]
# The spine's head: its two tongues go up through the beam's floor.
COLUMN_HEAD = [[-.225, .225, -.14, 0, -.115, .115], [-.184, -.116, 0, .14, -.08, .04], [.116, .184, 0, .14, -.08, .04]]
# A square tube, open at both ends, with a plate across it for the magnet.
FRONT_RIB = [[-.13, .13, -.508, .51, -.11, -.081], [-.13, .13, -.508, .51, .081, .11], [-.13, -.101, -.508, .51, -.11, .11], [.101, .13, -.508, .51, -.11, .11],
             [-.10, .10, .33, .355, -.08, .08]]
# Round the hole for the front rail's riser.
RIB_HEAD = [[-.105, -.071, .035, .105, -.085, .085], [.011, .105, .035, .105, -.085, .085], [-.071, .011, .035, .105, .001, .085]]
RIB_CAP = [[-.13, -.01, -.095, .025, -.04, .13], [-.01, .13, .005, .025, -.09, .13], [-.105, .105, .025, .095, -.09, .105]]
# A channel, open to the rear, with a hook over the beam at the top.
RAIL = [[-.12, .12, -.975, .975, -.086, -.058], [-.12, -.095, -.975, .975, -.086, .1475], [.095, .12, -.975, .975, -.086, .1475], [-.095, .095, .947, .975, -.1475, -.086]]
# Its tongue lies in the band's slot.
BRACKET = [[-.30, .07, -.07, .07, -.094, .094], [.07, .30, -.06, -.022, -.06, .06]]
# It lies on a ledge at either end, a block behind each.
BAND_FLOOR = [[-.104, .104, -.0105, .0125, -.754, .754]]
# A plate, bent over the rail at the top.
RAIL_COVER = [[-.12, .12, -.98, .98, .105, .13], [-.12, .12, .972, .98, -.13, .105]]
# It leans with its rib.
RIB_COVER = [[round(.339*y-.012, 3), round(.339*(y+.0588)+.012, 3), round(y, 4), round(y+.0588, 4), -.11, .11] for y in (-.235+.0588*n for n in range(8))]
# Without its stem, which hangs in the rack and stands in its bracket.
POST = [[-.075, .075, -.165, .365, -.075, .075]]
SOLIDS = {"ch-233": RAIL_COVER, "ch-271": RIB_COVER, "ch-261": POST, "ch-201": RIB_FOOT, "ch-202": HEADER, "ch-203": RIB_CHANNEL, "ch-204-r": RIB_KNEE, "ch-205-r": REAR_FORK, "ch-211": SPINE_FOOT, "ch-214": COLUMN_HEAD,
          "ch-206-r": FRONT_RIB, "ch-206-l": FRONT_RIB, "ch-207-r": RIB_HEAD, "ch-226-r": RIB_CAP, "ch-231": RAIL, "ch-243": BRACKET, "ch-244": BAND_FLOOR}
MIRRORED = {"ch-207-l": "ch-207-r", "ch-204-l": "ch-204-r", "ch-205-l": "ch-205-r", "ch-226-l": "ch-226-r"}
# Pages whose pieces lie one on the other in their rack: the second waits for the first.
PILED = ["floors"]
# Pins that stand up through a crane load: it goes down over them.
THROUGH = ["d-40120"]
