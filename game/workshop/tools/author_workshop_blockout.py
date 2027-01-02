"""Author the robot workshop's shared spatial contract and derived solid groups.

Equipment and content consume workshop-layout.json. The old leg author remains
responsible for structural recipes; this author owns the wider spatial blockout.
No player/access simulation or rendered verification is performed here.
"""
from __future__ import annotations

import argparse
import json
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import bell_storage  # noqa: E402  bell stock through the cooling hoops
import bell_lip_storage  # noqa: E402  bell skid and aisle 9
import chamber_storage  # noqa: E402  screw rings and wedge bed
import pump_storage  # noqa: E402  aisle 8 behind staging
import thrust_storage  # noqa: E402  its end wall
import engine_stands  # noqa: E402  the bed the engines are built on
import author_band  # noqa: E402  clamp bands on the end wall of aisle 2
import finger_storage as fingers
import armour_stock
import chest_storage  # noqa: E402  aisle 6's new half
import chest_racks  # noqa: E402  the chest's largest pieces, on the open floor
import chest_neck  # noqa: E402  the neck's trestles and what is built on them
import leg_engine_storage  # noqa: E402  the calf engines, in aisles 1 and 5
import core_storage  # noqa: E402  the power core's shelves and waiting rack
import foot_sources as fs  # noqa: E402  FA-02 foot frames, bounds and crane points
import workshop_zones as zones  # noqa: E402  zone grid and anchors
from robot_datums import HEAD_Y, HINGE_Y, HINGE_Z, SHOULDER_X  # noqa: E402
from workshop_zones import at  # noqa: E402

ASSETS = Path(__file__).resolve().parents[1] / "assets"
# {trip: [bearing in degrees, distance]} of the crane rider's platform from its load.
RIDER_SIDES = json.loads((Path(__file__).resolve().parent / "rider_sides.json").read_text())
PATH = ASSETS / "workshop-layout.json"

# Places the crane serves, each defined once (X, Z on the floor). A place's rig,
# the crane trips to and from it (crane_routes.py) and those trips' ride lamps
# follow these values: move one and regenerate. Stage setup then drives every
# trip through the crane's collision sweep. The gantry and robot (data["robot"])
# are not anchored yet; trips to them read the robot entries.
# Shared build/arm-parking centreline; hip tracks and fixed infrastructure stay put.
LIMB_X = zones.ANCHORS["limb"][0]
# Leg rig lying axis height (leg root): 2.35 m for the one-sided holder
# (design/game/leg-holder-and-gantry-grip.md, Revision 3.1; was 2.70 interim).
LYING_Y = 2.35
HEAVY_BAY = zones.ANCHORS["module"]
# The prepared torso modules wait in the assembly stores west of the Final
# Assembly Bay. The module stores beside the Heavy Module Bay can't take them:
# the chest module is 5.8 m wide and 5.2 m tall, the orientation balcony
# overhangs the zone's north-west corner and the hangar spawn stands in it.
STORAGE = {"backpack": at("torso_stores", 0, 7.5)}
FOOT_STORES = {"right_foot": at("right_foot")}
# Leg holder Revision 3.3: the right foot waits on sole pallet #2 on its store's
# pallet stand, and empty pallet #1 goes to a rest of four low pads beside it
# (X, Z of a foot root, as FOOT_STORES). Both stand in the staging area north
# of the Foot Bay (reorganise 2026-12-22), the rest south of the store, so
# both trips to the foot rig are short.
# The rest is one frame with the store: its two rails run on to the store's legs
# (floor budget, 2026-12-29). The crane lowers the pallet past the store's pallet, so
# half a metre stays between their ends (audit).
PALLET_REST = at("right_foot", 0, 4.01)
PALLET_REST_TOP = .30
# Pad (stand and rest) centres under a pallet, in its sole frame (x, z): clear
# of the centre opening, 1.2 m either side of the pallet's centre.
PALLET_PADS = [(-.55, -2.0), (.55, -2.0), (-.55, .4), (.55, .4)]
# The left foot is built on the foot rig (FA-02 build design, 2026-12-20). Its
# jig holds the sole datum SOLE_Y above the floor, the sole support's handover.
SOLE_Y = .55
# The foot dispatch (jig, pit, kit table, panels, the foot rig's source and the
# sole datum) sits 1.70 m south of its first place so the jig-held and rolled
# foot stay 0.6 m short of the tailstock portal (leg holder Revision 3.2).
FOOT_DZ = round(zones.ANCHORS["foot"][1]-6.3, 6)
assert zones.ANCHORS["foot"][0] == LIMB_X, "the foot dispatch stands on the limb lane"
# The Foot Bay is where the foot is built (FA-02 identity switch Phase 4,
# option A, 2026-12-22): its floor pad, corner marks, and roof light
# cover the jig, the kit table, the cradle rack, both foot panels and
# Workbenches 1-4 (reorganise 2026-12-22), between the bays around it (bulky
# x 8.75, staging z 0.2, limb z 7.8). The east edge runs 5 cm under the east
# crane column's base (x 24.9-25.7, z 0.6-1.4).
# The foot's kit is in the hall's aisles 1-2; the right foot's store and the empty
# pallet's rest are in staging.
FOOT_BAY = (*at("foot", -5.25, -3.4), *at("foot", 10.85, 3.1))
FOOT_BAY = (FOOT_BAY[0], FOOT_BAY[2], FOOT_BAY[1], FOOT_BAY[3])
# Ankle cradle rack (FA-103-L's four feet on 0.3 m posts): against the west side
# of the kit table, one island with it (floor budget, 2026-12-29), inside the
# Foot Bay, out of the jig sweep and off the carrier route. The table is worked
# from its other side. The C01 ride hangs its platform 3.9 m west of the hook:
# at the pickup it stands on clear floor north of the hip's heavy parts, and at
# the landing beside the jig it stays south of this rack. Frame (x, z) of the
# cradle on the rack, its FA-01 origin.
CRADLE_PAD = at("foot", -3.68, -2.4)
# The leg members' racks: how far each stands from X (left, right), and the right
# ones right_z beyond. The knee forks are 1.6 m wide with their thigh lugs and
# lift straight up past their neighbours' braces and handles; the right one stays
# short of the shins' ride decks.
LEG_RACKS = dict(x=zones.ANCHORS["structural_stock"][0], z=zones.ANCHORS["structural_stock"][1], right_z=dict(shin=.7, fork=.35, spar=.7),
                 at=dict(shin=(0, 1.5), fork=(3.25, 5.0), spar=(6.4, 7.5)))
ARM_PARKING_X, ARM_PARKING_Z = zones.ANCHORS["arms"]
ARM_STATION_Z = round(zones.ANCHORS["limb"][1]-4.6, 6)
# The arm cassette crosses the tailstock portal (crosshead top 6.4) on its way
# from parking to the station: its underside travels 0.6 m above it.
CASSETTE_LIFT = 7.0
# The right arm on its way down the bay to the arm rig: its hand hangs lower.
RIGHT_ARM_CARRY = 7.4
RIGHT_ARM_STORE = at("arms", 9.3, 1.05)
# The mobile work platform parks beside the Heavy Module Bay.
MOBILE_PARKING = at("module", 3.05, 6.3)  # west of the crane's boarding spot
# Empty hooks change lane in front of the gantry at Z and travel at empty_y.
TRANSFER_LANE = dict(z=13.0, empty_y=20.6)
# How far above its seat a plate for the hanging leg travels.
DOCKED_TRAVEL = 8.7


def r(value):
    value = round(value, 6)
    return 0.0 if value == 0 else value


def pose(position, rotation=(0, 0, 0)):
    return dict(position=list(position), rotation_degrees=list(rotation))


HALL_X0, WALL_Z = zones.ANCHORS["parts_hall"]  # west end; back wall inner face
UNIT = 0.6              # single-sided shelving depth
COL = 0.8               # one storage column
SIDE = 9*COL            # an aisle side holds nine columns
MOUTH_Z = round(WALL_Z+UNIT+SIDE, 6)  # front of all aisle shelving

END_BAY = .45           # an end bay's depth: from the shelving's mouth to the hall's edge

# The one parts hall (user decision 2026-12-22): every stocked part, sorted by
# family in build order. Aisle 1 (the foot) stands nearest the Foot Bay's jig,
# the hip aisles nearest the heavy-module rig. West -> east; n is build order.
SECTIONS = [
    dict(id="head", n=6, title="Shoulders & head", codes="SH · PD · HD", colour="#9c86cc", width=2.85),
    dict(id="limbs_torso", n=5, title="Limbs & torso", codes="LG · CH · BP", colour="#3f8a94", width=2.85),
    dict(id="hip_2", n=4, title="Hip", codes="PV", colour="#5f9bd1", width=2.85),
    dict(id="hip_1", n=3, title="Hip", codes="PV", colour="#5f9bd1", width=2.85),
    dict(id="foot_2", n=2, title="Foot", codes="FA · PC", colour="#39464b", width=2.85),
    dict(id="foot_1", n=1, title="Foot", codes="FA", colour="#39464b", width=2.85),
]
FASTENER_COLOUR = "#aab6b8"
# Aisle groups share one run of shelving: up the east side from the mouth,
# across the back, down the west side, then on into the next aisle. A kit fed
# by its author (the foot's frame-up kit, the hip rig's kit) fills the run
# from its start and the hall's own stock from its end, so neither moves a
# bin when the other gains or loses a family (fixed bin slots). The hardware
# bank stands on the mouth of the divider between the foot and hip aisles.
GROUPS = [("foot", ["foot_1", "foot_2"]), ("hip", ["hip_1", "hip_2"]), ("limbs_torso", ["limbs_torso"]), ("head", ["head"])]
FASTENER_DIVIDER = ("foot_2", "hip_1")

# The hall's own stock, per group, in its fixed slot order from the run's end.
# (module, families, label): ("d", [families]) drawer column, 3 tiers;
# ("s", [families]) open shelf column, 3 tiers; ("c", [families]) compact
# cabinet of 12 drawers; ("L", [low, high]) large-part bay, 2 columns wide, 2
# decks; ("P", [panel]) upright panel rack, 2 columns wide, low deck only.
HALL_STOCK = {
 "foot": [("L",["FA-605-L","FA-605-R"],"Main input harness"),("d",["FA-305","H-24120","FA-222-A"],"Heel fittings"),("d",[None,None,None],None),("s",["FA-220-A","FA-220-B","FA-221-A"],None),
          # FA-02 part numbers (fa02-identity-switch-plan.md §5).
          ("d",["FA-527-A","FA-528","FA-529-B"],"Pitch actuator"),("d",["FA-529-A","FA-530",None],None),("s",["FA-525-A","FA-525-B","FA-526-A"],None),
          ("s",["FA-510-A","FA-511-A","FA-512-A"],"Pitch actuator"),("s",["FA-514-A","FA-516-A","FA-517-A"],None),("s",["FA-518-A","FA-519-A","FA-521-A"],None),
          ("d",["FA-515-A","FA-520-A","FA-522-A"],None),("d",["FA-523-A","FA-524-B","FA-524-A"],None)],
 "hip": [("L",["PV-120","PV-552-L"],None),("L",["PV-130","PV-552-R"],None),("s",["PV-P60220"],None)],
 "limbs_torso": [("c",["LG-H24100","H-36090",None,"LG-521","LG-155","LG-256","LG-500","LG-505"],"Legs"),("s",["LG-130","LG-135","LG-150"],None),("L",["LG-140","LG-460-B"],None),("s",["LG-513","LG-125","LG-330"],None),("s",["LG-240-L","LG-242-L"],None),
                 ("d",["CH-100","CH-H36160","CH-W36"],"Chest"),("d",["BP-100","BP-K40","BP-K60"],"Backpack"),("d",["BP-P40","BP-P60"],None)],
 # Keep the aisle's full backing and the eye rest on its original deck.
 "head": [("L",[None,None],None)]*2+[("L",[None,"HD-601"],None),("L",[None,None],None),("s",[None]*3,None)],
}
# Pauldron and shoulder stock opens the head aisle: they go on before the head,
# and the limbs aisle's mouth holds the leg armour kit (leg-armour.json hall_modules).
PAULDRON_STOCK = [("d",["PD-H20120-A","PD-H20120-B"],"Pauldrons"),("P",["PD-100-A"],None),("L",["PD-100-B",None],None),
                  ("L",["SH-120","SH-130"],"Shoulders"),("L",["SH-100-A","SH-100-B"],None),("s",["SH-110-L","SH-110-R"],None),
                  ("d",["SH-H24240","SH-P40","SH-K40"],None),("d",["SH-W24"],None)]
# The hardware bank (W2, 2026-12-25): every fastener the player fetches for more
# than one section has its one home here, and no bin elsewhere, and so do all the
# power core's screws: its parts fill two aisles, and one stop fetches a step's
# hardware. Any other fastener only one section fetches stays beside that
# section's parts. S-24090 does too: the hip's
# come captive on its panels, so only the legs' are fetched.
# Three sizes of drawer: `clear` is the room inside (across, up, in), `rows` the
# rows of that size, bottom size first. A size fills left to right from its row
# nearest the middle (`from_top`), append-only like the bins: None is an empty drawer.
HARDWARE = [
 dict(size="large", clear=[.54,.25,.35], across=2, pitch=.28, rows=2, from_top=True, families=["H-24070","H-36140"]+chest_storage.BANK["large"]),
 dict(size="medium", clear=[.27,.12,.17], across=4, pitch=.14, rows=5, from_top=True, families=["H-12030","H-12040","H-12050","W-24","W-36"]+core_storage.SCREWS+chest_storage.BANK["medium"]+leg_engine_storage.BANK["medium"]),
 dict(size="small", clear=[.135,.06,.085], across=8, pitch=.07, rows=6, from_top=False, families=[None,None,None,"W-12"]+chest_storage.BANK["small"]+leg_engine_storage.BANK["small"]+thrust_storage.BANK["small"]+["H-06025","D-08030","H-08020","G-01","H-08035"]+chest_storage.HEAD_BANK),
]
# The head and chest share 44 cap screws. Exchange their small drawer
# for the shorter M10 stock's medium drawer without moving other fronts.
medium, small = HARDWARE[1]["families"], HARDWARE[2]["families"]
medium[medium.index("H-10020")], small[small.index("C-12030")] = "C-12030", "H-10020"
SHARED = [f for d in HARDWARE for f in d["families"] if f]
BANK_PLINTH, BANK_SHEET = .14, .018   # under the lowest drawers; each side
WIDTHS = {"L":2, "l":2, "P":2, "X":3, "R":3, "t":.5}   # columns a module takes; every other one takes one
# The longest hand part (LG-512, 2.47 m, carried upright) passes under anything
# this high however the player looks: the aisle signs and the deep aisles' roof.
CARRY_CLEAR = 3.4
# Deep aisles (F6, 2026-12-25): the wall behind the aisle opens and its shelving
# runs on under a low roof, so every section's parts have room from the start.
# A deep half has one section's name over it; making another aisle deep is one
# more entry here (test_workshop_layout.py makes all six deep). `title` None
# hangs no sign. Its bins lead
# away from the opening, append-only like the rest: `west` starts at the
# opening, `east` after the bins that stood on the end wall (_runs). ("X", [low,
# high]) is a bay for long parts, 3 columns wide; ("T", [part]) and ("t",
# [part]) are tall bays, one and half a column wide, for a part standing on end,
# t in pairs; ("m", [23]) is a cabinet of 21 small drawers over two wide ones.
# `back`, if any, is the end wall's, west to east. Every family named here has
# its place kept; it is stocked once its author lists it in `hall_bays`, and
# until then its shelf stands empty. Whatever a side has left after its planned
# bays, and the end wall, is filled with empty bays (_empty_bays).
DEEP_LENGTH = 16*COL          # each side's new shelving, from the old end wall's front
DEEP_ROOF = CARRY_CLEAR       # underside of the low roof, and the opening's height
DEEP_WALL = .3
LEGS_COLOUR = "#3f8a94"
DEEP_AISLES = {
 "hip_2": dict(id="cockpit", title="Cockpit", codes="CH", colour=chest_storage.COLOUR, west=chest_storage.cockpit(), east=chest_storage.EAST, back=chest_storage.BACK),
 "foot_1": dict(id="leg_drives", title="Leg drives", codes="LG", colour=LEGS_COLOUR,
    west=[("L",["LG-341","LG-343"]),("L",["LG-346-A","LG-346-B"]),("L",["LG-353",None]),("s",["LG-340","LG-345-A","LG-345-B"]),
          ("c",["LG-342","LG-344","LG-347","LG-348","LG-349","LG-350","LG-351","LG-352","LG-354","LG-P95280","LG-K95",None]),
          *leg_engine_storage.WEST,
          # The knee cylinders' works.
          ("c",["LG-355","LG-356","LG-357","LG-358","LG-359","LG-360","LG-361","LG-362","LG-363","LG-364","LG-365",None]),
          *leg_engine_storage.WEST_BACK],
    east=leg_engine_storage.EAST, back=leg_engine_storage.BACK[:1]+chest_storage.BACK_1+leg_engine_storage.BACK[2:]),
 # The power core's bench parts, then its shell (core_storage.py).
 "foot_2": dict(id="core_works", title="Power core", codes="PC", colour=core_storage.COLOUR, west=core_storage.STOCK["2W"][1]+chest_storage.WEST_2, east=chest_storage.EAST_2, back=author_band.BAYS),
 "hip_1": dict(id="core_shell", title="Core shell", codes="PC", colour=core_storage.COLOUR, west=core_storage.STOCK["3W"][1]+chest_storage.WEST_3, east=chest_storage.shoulder_bays(), back=chest_storage.BACK_3),
 "limbs_torso": dict(id="legs", title="Legs", codes="LG", colour=LEGS_COLOUR,
     west=[("L",["LG-444","LG-460-A"]),("X",["LG-503-L","LG-510"]),("X",["LG-506-B","LG-480"]),leg_engine_storage.LEGS[0],("m",fingers.M),("c",fingers.C),leg_engine_storage.LEGS[2],("L",[None,None])],
     back=[("X",["LG-260-A","LG-260-B"])],
     east=[("L",["LG-250-L","LG-255"]),("L",["LG-501-L","LG-230"]),("c",["LG-502-A","LG-502-B","LG-506-A","LG-520-A","LG-520-B","LG-520-C"]),("X",["LG-504","LG-511"]),("d",["LG-H12230",*fingers.OTHER]),("L",["LG-244-L","LG-430"]),("L",["LG-470",None]),("d",fingers.D)]),
 # The chest's screws and frame (chest_storage.py), its end wall too.
 "head": chest_storage.deep(),
}


def _deep_place(a, side):
    """place(pos, w) along one side of a deep aisle's new half, from the opening back."""
    x0, facing = (a["x1"], "west") if side == "east" else (a["x0"]-UNIT, "east")
    return lambda p, w: dict(x0=round(x0,3), x1=round(x0+UNIT,3), z0=round(WALL_Z+UNIT-p-w,3), z1=round(WALL_Z+UNIT-p,3), facing=facing)


def _runs(aisles, reverse=False):
    """A group's shelving run as faces: (aisle, face, length, place) where
    place(pos, w) gives the column rectangle `pos` metres along the face."""
    faces = []
    for a in aisles:
        a0, a1 = a["x0"], a["x1"]
        # East side, mouth -> back; facing west into the aisle.
        faces.append((a, "east", SIDE, lambda p, w, a1=a1: dict(x0=round(a1,3), x1=round(a1+UNIT,3), z0=round(MOUTH_Z-p-w,3), z1=round(MOUTH_Z-p,3), facing="west")))
        # Back wall, east -> west; facing south. A deep aisle has none: the bins
        # that stood there lead its new half's east side, in the same order.
        back = a1-a0-.2
        if a["id"] in DEEP_AISLES:faces.append((a, "east", int(back/COL)*COL, _deep_place(a, "east")))
        else:faces.append((a, "back", back, lambda p, w, a1=a1: dict(x0=round(a1-.1-p-w,3), x1=round(a1-.1-p,3), z0=WALL_Z, z1=round(WALL_Z+UNIT,3), facing="south")))
        # West side, back -> mouth; facing east.
        faces.append((a, "west", SIDE, lambda p, w, a0=a0: dict(x0=round(a0-UNIT,3), x1=round(a0,3), z0=round(WALL_Z+UNIT+p,3), z1=round(WALL_Z+UNIT+p+w,3), facing="east")))
    if reverse:
        faces = [(a, face, length, (lambda place, length: lambda p, w: place(length-p-w, w))(place, length)) for a, face, length, place in reversed(faces)]
    return faces


def _fill(faces, modules):
    """Columns for modules laid along the faces in order: (face index, start, end, column)."""
    out = []
    i, pos = 0, 0.0
    for module, families, label in modules:
        w = WIDTHS.get(module, 1)*COL
        while i < len(faces) and pos+w > faces[i][2]+1e-6:
            i, pos = i+1, 0.0
        assert i < len(faces), ("parts hall run full", faces[0][0]["id"], families)
        a, face, length, place = faces[i]
        out.append((i, pos, pos+w, dict(section=a["id"], face=face, type=module, families=list(families), label=label, **place(pos, w))))
        pos += w
    return out


def _empty_bays(count):
    """Modules that fill `count` columns of shelving with nothing planned for it yet."""
    return [("L", [None, None])]*(count//2)+[("s", [None]*3)]*(count % 2)


def deep_half(a, deep, columns, stocked, *, standalone=False):
    """A deep aisle's new half: its room, section, shelving units and bins."""
    z1, z0 = round(WALL_Z+UNIT,3), round(WALL_Z+UNIT-DEEP_LENGTH,3)
    x0, x1 = round(a["x0"]-UNIT,3), round(a["x1"]+UNIT,3)
    back = round(z0-UNIT,3)
    room = dict(aisle=a["id"], x0=x0, x1=x1, z0=back, z1=WALL_Z, roof=DEEP_ROOF)
    section = dict(id=deep["id"], n=a["n"], title=deep["title"], codes=deep["codes"], colour=deep["colour"],
                   width=a["width"], x0=a["x0"], x1=a["x1"], z0=z0, z1=z1, cx=a["cx"],
                   sign_z=round(WALL_Z+.22,3))  # on the opening's lintel
    units = [dict(id=deep["id"]+"_west", x0=x0, x1=a["x0"], z0=back, z1=WALL_Z, spine="x0", joins="z1"),
             dict(id=deep["id"]+"_east", x0=a["x1"], x1=x1, z0=back, z1=WALL_Z, spine="x1", joins="z1"),
             dict(id=deep["id"]+"_back", x0=a["x0"], x1=a["x1"], z0=back, z1=z0, spine="z0")]
    # A standalone aisle has no shallow runs at the opening. Its shelving
    # starts at the next full pitch, 200 mm inside the door.
    if standalone:
        section["z1"] = round(z1-COL, 3)
        # The isolated room has its own steel roof posts in the blind
        # rear corners. Side runs end at their last cabinet, flush against
        # the posts, instead of filling that whole corner with a solid.
        room["corner_posts"] = UNIT
        for unit in units[:2]:
            unit["z0"] = z0
            del unit["joins"]
            unit["z1"] = section["z1"]
    bins = []
    def lay(face, place, pos, modules, length):
        for module, families in modules:
            w = WIDTHS.get(module, 1)*COL
            assert pos+w <= length+1e-6, ("deep aisle full", a["id"], face, families)
            bins.append(dict(section=deep["id"], face=face, type=module, label=None,
                             families=[f if f in stocked else None for f in families], **place(pos, w)))
            pos += w
        return pos
    for side in ("west", "east"):
        place = _deep_place(a, side)
        # The east side goes on from the old end wall's bins (z1 - z0 of each).
        moved = [c for c in columns if c["x0"] == place(0, COL)["x0"] and c["z1"] <= z1]
        pos = lay(side, place, max([z1-c["z0"] for c in moved], default=COL if standalone else 0.0), deep[side], DEEP_LENGTH)
        lay(side, place, pos, _empty_bays(round((DEEP_LENGTH-pos)/COL)), DEEP_LENGTH)
    # The end wall, centred, facing the opening.
    count = int(a["width"]/COL)
    west = a["cx"]-count*COL/2
    lay("back", lambda p, w: dict(x0=round(west+p,3), x1=round(west+p+w,3), z0=back, z1=z0, facing="south"), 0.0, deep.get("back") or _empty_bays(count), count*COL)
    return room, section, units, bins


def hardware_bank(x0, x1):
    """The bank's drawers, by their fronts: x from the bank's middle, y up from the floor."""
    out = dict(x0=x0, x1=x1, z0=MOUTH_Z, z1=round(MOUTH_Z+END_BAY,3), colour=FASTENER_COLOUR,
               clear={d["size"]: d["clear"] for d in HARDWARE}, drawers=[])
    inside, y = x1-x0-2*BANK_SHEET, BANK_PLINTH
    for size in HARDWARE:
        across, rows, w, h = size["across"], size["rows"], inside/size["across"], size["pitch"]
        assert size["clear"][0] < w and size["clear"][1] < h and size["clear"][2] < END_BAY and len(size["families"]) <= across*rows, ("hardware drawer", size["size"])
        for i in range(across*rows):
            row = rows-1-i//across if size["from_top"] else i//across
            out["drawers"].append(dict(size=size["size"], family=(size["families"]+[None]*across*rows)[i],
                                       x=r((i%across-(across-1)/2)*w), y=r(y+(row+.5)*h), w=r(w-.009), h=r(h-.008)))
        y += rows*h
    out["header"] = r(y)
    return out


def end_bays(armour, units):
    """Bays on the mouth ends of the shelving for parts too tall for a shelf, one
    part each, facing the open floor in front of the hall (like the hardware bank)."""
    out = []
    for uid, bays in armour["end_bays"].items():
        unit = next(u for u in units if u["id"] == uid)
        x = (unit["x0"]+unit["x1"]-sum(w for _, w in bays))/2
        for family, w in bays:
            out.append(dict(section="limbs_torso", face="end", type="F", families=[family], label=None,
                            x0=r(x), x1=r(x+w), z0=MOUTH_Z, z1=r(MOUTH_Z+END_BAY), facing="south"))
            x += w
    return out


def aisle_furniture(hall):
    """S1 openings in the fitted runs. Keep the original family arrays and the
    solid runs (including the other face of each shared divider) intact."""
    # Source dimensions in models/workshop/workshop.py, in metres.
    small = [((i % 3-1)*.25, round(1.8375-.225*(i//3), 4)) for i in range(21)]
    small += [(-.1875, .2625), (.1875, .2625)]
    compact = [((i % 2-.5)*.375, round(.3*(1+i//2), 3)) for i in range(12)]
    # The stock at .6 cannot go down to .375. Take 25 mm out of the
    # new blank row, and raise the sill by the same amount.
    deep = [(0, .4), (0, 1.275), (0, 1.725)]
    hall["furniture"] = dict(
        sections=[s["id"] for s in hall["sections"]],
        drawers=dict(m=small, c=compact, d=deep), spare_y=.8375,
        shelves=dict(s=[.21, .81, 1.41], L=[.21, 1.11], X=[.21, 1.11], P=[.21], T=[.21], t=[.21]))
    # The kinds aisle 6 brought have no earlier pitch to keep to. `across`: places side by side on a
    # shelf; core_storage.KINDS has where each stands.
    kinds = core_storage.KINDS
    fresh = dict(shelves={k: sorted({round(y/1000, 4) for _, y, *_ in kinds[k][1]}) for k in "kwfglR"},
                 drawers=dict(h=[(x/1000, y/1000) for x, y, *_ in kinds["h"][1]]))
    hall["furniture"]["across"] = {k: [x/1000 for x, y, *_ in kinds[k][1] if y == kinds[k][1][0][1]] for k in "kwfg"}
    old = dict(m=[(d["x"], d["y"]) for d in hall["small_cabinet"]],
               c=[((i % 2-.5)*.4, .3*(1+i//2)) for i in range(12)],
               d=[(0, y) for y in hall["drawer_centres"]])
    for kind, places in hall["furniture"]["drawers"].items():
        assert len(places) == len(old[kind]) and all(
            math.dist(before, after) <= .200001 for before, after in zip(old[kind], places)), kind
    for kind, levels in hall["furniture"]["shelves"].items():
        before = hall["shelves" if kind == "s" else "decks"]
        assert all(abs(a-b) <= .200001 for a, b in zip(before, levels)), kind

    # Turn broad panels on edge in the same slots. The two hip pairs
    # used to intersect the deck between them. Open tops keep them
    # below the carry clearance without moving either to another bay.
    hall["rotations"].update({
        "FA-300": [-90, 0, 0], "FA-403-L": [-90, 90, 0], "FA-404-L": [-90, 90, 0],
        **{f"PV-521-{side}": [0, 0, 90] for side in "LR"},
        **{f"PV-510-{side}": [-90, 90, 0] for side in "LR"},
        **{f"PV-530-{side}": [0, 90, 90] for side in "LR"},
    })
    # The unused pitch between FA-300 and FA-401-L still needs a
    # continuous back, plinth and posts, even without a bin.
    gap = next(c for c in hall["columns"] if "FA-300" in c["families"])
    hall["columns"].append(dict(gap, z1=gap["z0"], z0=round(gap["z0"]-.8, 3),
                                type="s", families=[], label=None))
    levels = {
        "LG-320-L": [.21, 1.05], "LG-325-L": [.21, 1.05], "LG-330": [.21, .81, 1.35],
        "LG-510": [.21, .99], "PC-207": [.21, .81, 1.35], "PV-111": [.21, 1.01],
        "FA-301": [.21, .96], "FA-400": [.21, .96], "FA-300": [.21, .96],
        "FA-101": [.24, 1.11], "PV-511": [.21, .74],
        "PV-521-L": [.21, 1.30], "PV-521-R": [.21, 1.30],
        "PV-540": [.33, 1.13], "PV-550": [.33, 1.13],
        # Keep both seals below the 1.95 m cap, with the ribs on their original deck.
        "BP-276": [.21, 1.05],
    }
    # Widen the rail deck into its neighbour. Keep the rail tips at
    # their authored position and the backs on the original 800 pitch.
    # Local X increases toward the mouth on this side.
    decks = {"FA-100-A": (1.88, -.14, 0), "FA-101": (1.36, -.16, -.16),
             "FA-104-B": (1.56, -.02, 0)}
    # Bring the two small bottom pieces forward under the lip. Keep
    # their card and the centre of the opening on the original pitch.
    hall["furniture"]["forward"] = {"PV-205": .135, "PV-502": .060, "BP-151": chamber_storage.BACK}
    # Keep the shoulder rings inside the lip, visible between the dividers.
    # Bring the thin plates to the lip, out from below the upper races.
    hall["furniture"]["forward"].update({"CH-804": .152, "CH-806": .141})
    hall["furniture"]["forward"].update({"CH-807": .040, "CH-817": .060, "CH-809": .028})
    # Keep the thin hatch seal visible at an oblique angle past the side sheet.
    hall["furniture"]["forward"]["CH-895-C"] = .105
    hall["rails"]["CH-895-C"][1] = r(hall["rails"]["CH-895-C"][1]+.105)
    # Bring the dock stock up behind the lip. Move each padded stop with its part.
    for number, depth in {163:.199, 165:.229, 166:.225, 164:.192, 172:.222, 173:.185,
                          171:.073, 174:.217, 175:.2, 176:.205, 153:.015, 170:.10,
                          157:.125, 155:.220, 158:.150, 167:.222, 154:.228, 168:.215}.items():
        family = f"CH-{number}"
        hall["furniture"]["forward"][family] = depth
        if family in hall["rails"]:
            hall["rails"][family][1] = r(hall["rails"][family][1]+depth)
    # Keep the back copy against its stop when making room for bell two.
    for family, setback in bell_lip_storage.SETBACK.items():
        hall["furniture"]["forward"][family] = -setback
        hall["rails"][family][1] = round(hall["rails"][family][1]-setback, 4)
    hall["furniture"]["shelves"].update(fresh["shelves"])
    hall["furniture"]["drawers"].update(fresh["drawers"])
    runs = {}
    for c in hall["columns"]:
        line = c["section"] if c["facing"] == "south" else c["x0"]
        runs.setdefault((line, c["facing"]), []).append(c)
        families = set(c["families"])
        if families & {"LG-512", "FA-300", "FA-401-L", "FA-403-L", "FA-404-L", "PV-103", "PV-521-L", "PV-521-R"}:
            c["open_top"] = True
        if families & {"PV-540", "PV-550"}:
            c["arms"] = True
        if "FA-100-A" in families:
            c["rail_end"] = True
        for family in families & decks.keys():
            c["span"], c["deck_x"], c["stock_x"] = decks[family]
        for family in families & levels.keys():
            c["levels"] = levels[family]
        if c.get("rests"):
            c["levels"] = [.21, hall["decks"][1]]
        if c["type"] == "R":
            c["arms"] = True
        # A bay with levels of its own may have fewer than its kind: what is planned past them has no place.
        rows = c.get("levels", hall["furniture"]["shelves"].get(c["type"]))
        if rows is not None:
            lost = [f for f in c["families"][len(rows)*len(hall["furniture"]["across"].get(c["type"], [0])):] if f]
            assert not lost, ("no shelf for", lost, c["section"])
        if c["type"] in hall["furniture"]["shelves"] and c["type"] not in fresh["shelves"]:
            before = hall["shelves" if c["type"] == "s" else "decks"]
            after = c.get("levels", hall["furniture"]["shelves"][c["type"]])
            for i, (old_level, level) in enumerate(zip(before, after)):
                family = c["families"][i] if i < len(c["families"]) else None
                dz = hall["furniture"]["forward"].get(family, 0)
                assert math.hypot(level-old_level, c.get("stock_x", 0), dz) <= .200001, c
    for (_, facing), run in runs.items():
        axis = "x" if facing == "south" else "z"
        run.sort(key=lambda c: c[axis+"0"], reverse=facing == "east")
        run[0]["left_end"] = run[-1]["right_end"] = True
        # Only pairs of runs sharing an end take the wide end panel.
        if facing == "west":
            end = run[-1]
            for other in runs.get((end["x1"], "east"), []):
                if other["z1"] == end["z1"]:
                    end["paired_end"] = other["covered_end"] = True
        if facing == "south":
            aisle = next(a for a in hall["sections"] if a["id"] == run[0]["section"])
            run[0]["return_left"] = round(run[0]["x0"]-aisle["x0"], 3)
            run[-1]["return_right"] = round(aisle["x1"]-run[-1]["x1"], 3)
        half = False
        for c in run:
            if half:
                assert c["type"] == "t"
                c["shared_deck"] = True
                half = False
                # The floor hoist takes this bay's part out: no keeper before it (part_storage.gd).
                if set(c["families"]) & chest_storage.PLUMB:c["hoisted"] = run[run.index(c)-1]["half_bar"] = True
            elif c["type"] == "t":
                half = True
        assert not half


def parts_hall():
    out = dict(sections=[], units=[], columns=[], panel_lean_degrees=9, height=2.1,
               drawer_centres=[.6, 1.1, 1.6], shelves=[.4, .93, 1.46], decks=[.35, 1.15],
               header=[CARRY_CLEAR, round(CARRY_CLEAR+.5,3)], strip_width=.12,
               # Degrees in shelf space. Local +Z points out into the aisle.
               rotations={
                   "FA-605-L": [60,90,0], "FA-605-R": [60,90,0],
                   "PV-200": [0,0,90], "PV-120": [90,0,0], "PV-130": [0,0,0],
                   "LG-140": [0,0,0], "SH-120": [0,90,0], "SH-130": [0,90,0],
                   "SH-100-A": [0,0,90], "SH-100-B": [0,0,90],
                   "SH-110-L": [90,0,0], "SH-110-R": [90,0,0],
                   "PD-100-B": [90,0,0],
                   "FA-510-A": [0,0,90], "FA-518-A": [0,0,90], "FA-516-A": [0,0,90],
               })
    x = HALL_X0
    out["units"].append(dict(id="outer_west", x0=x, x1=round(x+UNIT,3), z0=WALL_Z, z1=MOUTH_Z, spine="x0"))
    x += UNIT
    aisles = {}
    for i, s in enumerate(SECTIONS):
        a0, a1 = round(x,3), round(x+s["width"],3)
        sec = dict(s, x0=a0, x1=a1, z0=round(WALL_Z+UNIT,3), z1=MOUTH_Z, cx=round((a0+a1)/2,3))
        out["sections"].append(sec)
        aisles[s["id"]] = sec
        if s["id"] not in DEEP_AISLES:
            out["units"].append(dict(id=s["id"]+"_back", x0=a0, x1=a1, z0=WALL_Z, z1=round(WALL_Z+UNIT,3), spine="z0"))
        x = a1
        last = i == len(SECTIONS)-1
        d = UNIT if last else 2*UNIT
        out["units"].append(dict(id=("outer_east" if last else "divider_%d"%(i+1)), x0=round(x,3), x1=round(x+d,3), z0=WALL_Z, z1=MOUTH_Z, **(dict(spine="x1") if last else {})))
        x += d
    out["hall"] = dict(x0=HALL_X0, x1=round(x,3), z0=WALL_Z, z1=MOUTH_Z)
    # Kits from their authors: the foot's frame-up kit (foot-build-content.json)
    # and the hip rig's (hip-workshop.json hall_modules).
    foot = [k["family"] for k in json.loads((ASSETS / "foot-build-content.json").read_text())["kit"] if k["family"] not in SHARED]
    hip = json.loads((ASSETS / "hip-workshop.json").read_text())
    armour = json.loads((ASSETS / "leg-armour.json").read_text())
    wiring = json.loads((ASSETS / "leg-wiring.json").read_text())
    kits = {"foot": [(t, fams, "Foot kit" if i == 0 else None) for i, (t, fams) in enumerate(kit_modules(foot))],
            # The aisle header already names the hip; no kit label.
            "hip": [(t, [None if f in hip["rests"] else f for f in fams], None) for t, fams in hip["hall_modules"]],
            "limbs_torso": [(t, fams, "Leg armour" if i == 0 else None) for i, (t, fams) in enumerate(armour["hall_modules"] + wiring["hall_modules"])],
            "head": PAULDRON_STOCK}
    for group, ids in GROUPS:
        run = [aisles[i] for i in ids]
        faces = _runs(run)
        ahead = _fill(faces, kits.get(group, []))
        behind = _fill(_runs(run, reverse=True), HALL_STOCK[group])
        if group == "hip":
            # The barrels stand on a deck kept for them, not in a bin (part_storage.gd).
            for (_, families), (*_, column) in zip(hip["hall_modules"], ahead):
                rests = {str(i): f for i, f in enumerate(families) if f in hip["rests"]}
                if not rests:continue
                column["rests"] = rests
                for f in rests.values():
                    for x, y, z in [b["home"] for b in hip["builds"] if b["base"].startswith(f+"__")]:
                        assert column["x0"]+.1 < x < column["x1"]-.1 and column["z0"]+.1 < z < column["z1"]-.1, ("a build stands off its shelf", f, x, z)
        # The two fills meet only when the run is full.
        n = len(faces)
        for i, a0, a1, _ in ahead:
            for j, b0, b1, _ in behind:
                k, length = n-1-j, faces[n-1-j][2]
                assert not (i == k and a0 < length-b0-1e-6 and length-b1 < a1-1e-6), ("parts hall run full", group)
        out["columns"] += [c[3] for c in ahead]+[c[3] for c in behind]
    # The power core's door parts, in the open half of aisle 2's east side.
    depth, modules = core_storage.STOCK["2E"]
    _, face, _, place = _runs([aisles["foot_2"]])[0]
    pos = round(depth+MOUTH_Z, 6)
    for module, families in modules:
        w = WIDTHS.get(module, 1)*COL
        out["columns"].append(dict(section="foot_2", face=face, type=module, families=list(families), label=None, **place(pos, w)))
        pos += w
    assert pos <= SIDE+1e-6, "the core's door parts run past the aisle's open half"
    out["small_cabinet"] = core_storage.small_cabinet()
    # Each deep aisle's new half.
    out["deep"] = []
    knee = json.loads((ASSETS / "knee-cylinders.json").read_text())
    engines = json.loads((ASSETS / "leg-engine" / "engine-fit.json").read_text())
    stocked = armour.get("hall_bays", [])+wiring.get("hall_bays", [])+knee["hall_bays"]+engines["hall_bays"]+author_band.STOCK+fingers.STOCK
    planned = [f for deep in DEEP_AISLES.values() for side in ("west","east","back") for _, families in deep.get(side, []) for f in families]
    assert set(stocked) <= set(planned), ("no place kept in a deep aisle", set(stocked)-set(planned))
    for aisle, deep in DEEP_AISLES.items():
        room, section, units, bins = deep_half(aisles[aisle], deep, out["columns"], stocked+core_storage.families()+chest_storage.stocked()+leg_engine_storage.stocked())
        out["deep"].append(room); out["sections"].append(section); out["units"] += units; out["columns"] += bins
        # Whole builds lying on a deck kept for them, not stock in a bin (part_storage.gd).
        for column, planned_here in zip([c for c in bins if c["face"] == "west"], deep["west"]):
            for family in set(planned_here[1]) & set(knee["rests"]):column.setdefault("rests", {})[str(planned_here[1].index(family))] = family
    room, section, units, bins = deep_half(pump_storage.AISLE, dict(thrust_storage.RUN, east=thrust_storage.RUN["east"]+chest_storage.ENGINE_END), [],
                                            chest_storage.stocked() + pump_storage.STOCK + chamber_storage.STOCK + thrust_storage.stock(json.loads((ASSETS / "boosters/thrust.json").read_text())), standalone=True)
    out["deep"].append(room)
    out["sections"].append(section)
    out["units"].extend(units)
    out["columns"].extend(bins)
    bell = json.loads((ASSETS / "boosters/bell.json").read_text())
    room, section, units, bins = deep_half(bell_storage.AISLE, bell_lip_storage.RUN, [],
                                            bell_lip_storage.stock(bell), standalone=True)
    out["deep"].append(room)
    out["sections"].append(section)
    out["units"].extend(units)
    out["columns"].extend(bins)
    tray = next(c for c in out["columns"] if c["section"] == "cockpit" and c["face"] == "east" and c["z1"] == -9.85)
    assert tray["type"] == "L" and not any(tray["families"])
    tray["receives"] = "pedal_plate"
    for room in out["deep"]:
        # Its own side walls: none where the next aisle is deep too.
        beside = dict(west=[o["x1"] for o in out["deep"]], east=[o["x0"] for o in out["deep"]])
        room["walls"] = [side for side, x in (("west",room["x0"]),("east",room["x1"])) if x not in beside[side]]
    for i, a in enumerate(out["columns"]):
        for b in out["columns"][i+1:]:
            assert min(a["x1"],b["x1"])-max(a["x0"],b["x0"]) < 1e-6 or min(a["z1"],b["z1"])-max(a["z0"],b["z0"]) < 1e-6, ("two bins in one place", a["families"], b["families"])
    for t, fams, _ in kits["foot"]:
        if t == "L":
            for f in fams:
                if f:out["rotations"].setdefault(f, FOOT_KIT_ROTATIONS.get(f, [0, 90, 0]))
    rotations = hip["kit_rotations"]
    for t, fams in hip["hall_modules"]:
        for f in fams:
            if f and f not in hip["rests"] and (t in ("L","X") or f in rotations):out["rotations"].setdefault(f, rotations.get(f, [0, 0, 0]))
    for f, turned in rotations.items():out["rotations"].setdefault(f, turned)   # and those in HALL_STOCK's bays
    out["rotations"].update(armour["kit_rotations"])
    out["end_bays"] = end_bays(armour, out["units"])
    out["rotations"].update(wiring["kit_rotations"])
    out["rotations"].update(knee["kit_rotations"])
    out["rotations"].update(engines["kit_rotations"])
    for column in out["columns"]:
        if column["type"] == "P" and column["families"][0]:
            # Panel fronts face source -Z. Turn them toward the aisle and lean back.
            out["rotations"][column["families"][0]] = wiring.get("rack_rotations", {}).get(column["families"][0], [out["panel_lean_degrees"],180,0])
    deck = next(c for c in out["columns"] if c["section"]=="legs" and c["face"]=="west" and c["families"]==[None,None])
    deck["rests"] = {"1":"AR-541"}
    # An assembled camera rests here, never loose camera stock.
    eye = next(c for c in out["columns"] if c["families"] == [None,"HD-601"])
    eye["families"][1] = None
    eye["rests"] = {"1": "HD-601"}
    opposite = next(c for c in out["columns"] if "PD-100-B" in c["families"])
    assert opposite["families"][1] is None
    opposite["rests"] = {"1": "HD-661"}
    shelved = chest_storage.bench_stock(out["columns"]) | core_storage.shelved() | chest_storage.shelved() | leg_engine_storage.shelved()
    # The stop touches the actual sloping sheet, post or intake wall
    # across the height of the rubber, clear of the outer envelope.
    for family in ("CH-335-R", "CH-335-L", "CH-323-R", "CH-323-L",
                   "CH-337-R", "CH-337-L", "CH-895-A", "CH-895-C",
                   "CH-892-A", "CH-892-C", "CH-988-R", "CH-988-L",
                   "CH-688", "CH-904", "CH-906-E"):
        shelved[family]["rail"] = leg_engine_storage.bearing(family, shelved[family], chest_storage.data())
    # The open fork bears on its web, inside the overall bounding box.
    if "HD-573" in shelved:
        head = json.loads((ASSETS / "head/head-parts.json").read_text())
        shelved["HD-573"]["rail"] = leg_engine_storage.bearing("HD-573", shelved["HD-573"], head)
    shelved.update(core_storage.shelved(json.loads((ASSETS / "boosters/band.json").read_text()),author_band.BAYS))
    pumps = json.loads((ASSETS / "boosters/pump.json").read_text())
    assert {p["family"] for p in pumps["parts"].values()} == set(pump_storage.STOCK)
    for family, stands in core_storage.shelved(pumps, pump_storage.BAYS).items():
        if stands and stands.get("lean"):
            stands["rail"] = leg_engine_storage.bearing(family, stands, pumps)
        shelved[family] = stands
    rings = json.loads((ASSETS / "boosters/chamber.json").read_text())
    shelved.update(chamber_storage.shelved(rings))
    shelved["BP-151"] = chamber_storage.ring_shelf(rings)
    shelved.update(thrust_storage.shelved(json.loads((ASSETS / "boosters/thrust.json").read_text())))
    shelved.update(bell_storage.shelved(bell))
    shelved.update(bell_lip_storage.shelved(bell))
    assert all(shelved.values()), ("no way to stand on its shelf", [f for f, stands in shelved.items() if not stands])
    out["rotations"].update({f: stands["rotation"] for f, stands in shelved.items()})
    # The rail a leaning part rests on: how high, and how far back of its middle.
    out["rails"] = {f: stands["rail"] for f, stands in shelved.items() if stands["rail"]} | hip["kit_rails"]
    out["same_stock"] = core_storage.SAME_STOCK
    aisle_furniture(out)
    # The hardware bank on the mouth of the divider between the foot and hip aisles, facing south.
    west, east = (aisles[i] for i in FASTENER_DIVIDER)
    d1 = next(u for u in out["units"] if u["x0"] == east["x1"] and u["x1"] == west["x0"])
    out["fasteners"] = hardware_bank(d1["x0"], d1["x1"])
    # Workbenches: the worker stands south (+Z) of the bench, facing north.
    def bench(n, x0, z0, letters, ids):
        stations = []
        for uid, letter, offset in zip(ids, letters, (.65, 1.95)):
            x = round(x0+offset, 3)
            stations.append(dict(id=uid, letter=letter, x=x, z=round(z0+.4,3), y=1.45, radius=.55))
        # The long hold: work too long for one stand (the 1.49 m hip cylinder)
        # hangs between both, centred on the bench, while neither stand holds
        # anything. Its sphere clears the pads: top 0.80 + pad 0.05 + 0.80.
        span = dict(id=f"bench_{n}_span", x=round(x0+1.3,3), z=round(z0+.4,3), y=1.65, radius=.8)
        reach = BENCH_REACH.get(n, 0)
        return dict(id=f"bench_{n}", title=f"Workbench {n}", x0=x0, x1=round(x0+2.6+reach,3), **(dict(reach=reach) if reach else {}),
                    z0=z0, z1=round(z0+.8,3), top=.8, stations=stations, span=span)

    # All four benches stand in the Foot Bay east of the jig, in two rows: the
    # foot's bench interludes (pitch actuator on 2, roll and forefoot drives and
    # junction box on 3 and 4); bench 1 holds the right foot's prepared heel
    # pads and pitch actuator while it is supplied.
    out["benches"] = [bench(n, *BENCHES[n], letters, ids) for n, letters, ids in
                      [(1, "AB", ["prep","prep2"]), (2, "CD", ["prep3","prep4"]), (3, "EF", ["prep7","prep8"]), (4, "GH", ["prep9","prep10"])]]
    # Keep the scenario homes and crane sources authoritative.
    from author_pauldrons import STORES
    builds = json.loads((ASSETS / "pitch-workshop.json").read_text())["builds"]
    # The frame-up foot retires the bench heel pads; its bench interludes start here too.
    foot_content = json.loads((ASSETS / "foot-build-content.json").read_text())
    builds = [b for b in builds if b["id"] not in foot_content["remove_builds"]]+[b for b in foot_content["builds"] if b["id"] in ("roll_drive","toe_drive","junction_box")]
    out["starts"] = [dict(build=b["id"], x=b["home"][0], z=b["home"][2]) for b in builds]
    out["stands"] = [dict(id=side+"_pauldron_store", x=x, z=z, w=1.2, d=1.3)
                     for side, (x,z) in STORES.items()]
    families = [f for col in out["columns"]+out["end_bays"] for f in col["families"] if f]+SHARED
    assert len(set(families)) == len(families), "Duplicate parts hall family"
    assert all(f in out["rotations"] for col in out["columns"] if col["type"] in ("L","X","T","t","k","w","f","g","l","R")
               for f in col["families"] if f), "Missing large-part storage rotation"
    return out


# The foot's frame-up kit in the hall's foot aisles. Long two-hand parts lie in
# large bays; everything else sits in compact cabinets of 12 drawers (2 wide,
# 6 high).
# Fixed bin slots (organisation strategy rule 4): module by module, each
# family's drawer or deck. Append-only: a family no longer in the kit leaves
# its slot empty, and a new one takes the next drawer of the last cabinet (or a
# new cabinet at the end), so no other bin moves. A new large pair is appended
# here by hand.
FOOT_KIT_SLOTS = [
    ('L', ['FA-100-A', 'FA-100-B']),
    ('L', ['FA-101', 'FA-102']),
    ('L', ['FA-104-B', 'FA-301']),
    ('L', ['FA-106', 'FA-300']),
    ('L', ['FA-105', 'FA-401-L']),
    ('L', ['FA-210', 'FA-403-L']),
    ('L', ['FA-402', 'FA-404-L']),
    ('L', ['FA-606-A', 'FA-400']),
    ('c', ['FA-107-A', 'FA-107-B', 'FA-107-C', 'FA-202', 'FA-203', 'FA-204', 'FA-205', 'FA-206', 'FA-207', 'FA-208', 'FA-209', 'FA-211']),
    ('c', ['FA-212', 'FA-213', 'FA-220-C', 'FA-220-D', 'FA-220-E', 'FA-220-F', 'FA-221-B', 'FA-222-B', 'FA-230-A', 'FA-230-B', 'FA-230-C', 'FA-230-D']),
    ('c', ['FA-230-E', 'FA-230-F', 'FA-303', 'FA-304', 'FA-405', 'FA-510-B', 'FA-510-C', 'FA-511-B', 'FA-511-C', 'FA-512-B', 'FA-512-C', 'FA-514-B']),
    ('c', ['FA-514-C', 'FA-515-B', 'FA-515-C', 'FA-516-B', 'FA-516-C', 'FA-517-B', 'FA-517-C', 'FA-518-B', 'FA-518-C', 'FA-519-B', 'FA-519-C', 'FA-520-B']),
    ('c', ['FA-520-C', 'FA-521-B', 'FA-521-C', 'FA-522-B', 'FA-522-C', 'FA-523-B', 'FA-523-C', 'FA-524-C', 'FA-524-D', 'FA-524-E', 'FA-524-F', 'FA-525-C']),
    ('c', ['FA-525-D', 'FA-525-E', 'FA-525-F', 'FA-526-B', 'FA-527-B', 'FA-529-C', 'FA-529-D', 'FA-529-E', 'FA-529-F', 'FA-601', 'FA-602', 'FA-603']),
    ('c', ['FA-604', 'FA-606-B', 'FA-606-C', 'FA-607', 'H-24060', 'H-36140', 'S-12050', 'FA-302']),
]
CABINET = 12
# Each large part lies along its bay, no deeper than the shelf; a part taller
# than the low deck's clearance stands on the top deck (reorganise 2026-12-22:
# in the Foot Bay racks they stuck out into the aisle). The two 2 m rails and
# the sole plate are longer than a bay and overhang its ends.
FOOT_KIT_ROTATIONS = {
    "FA-100-A": [0,90,0], "FA-100-B": [0,90,0], "FA-101": [0,0,0], "FA-102": [90,0,0],
    "FA-104-B": [0,90,0], "FA-301": [90,0,0], "FA-106": [0,0,0], "FA-300": [0,90,90],
    "FA-105": [0,0,0], "FA-401-L": [90,0,0], "FA-210": [0,0,0], "FA-403-L": [0,90,0],
    "FA-402": [0,0,0], "FA-404-L": [0,90,0], "FA-606-A": [0,0,0], "FA-400": [90,0,0],
}
# Benches (x0, z0) in the Foot Bay east of the jig, from the foot anchor: 3 and
# 4 side by side in the north row, 2 and 1 in the south row, each worker's
# metre to the south.
BENCHES = {3: at("foot", 2.99, -3.25), 4: at("foot", 5.59, -3.25), 2: at("foot", 3.9, -.6), 1: at("foot", 6.5, -.6)}
# Workbench 4's worktop and end leg reach this much further east than the others', up to the hand
# bench where it waits (floor budget, 2026-12-29). Its stands and long hold stay where they are.
BENCH_REACH = {4: .115}


def kit_modules(families, slots=FOOT_KIT_SLOTS, cabinet=CABINET):
    """The fixed slot table filled with the kit's families: [(type, families)]."""
    placed = {f for _, fams in slots for f in fams}
    modules = [(t, [f if f in families else None for f in fams]) for t, fams in slots]
    for f in families:
        if f in placed:continue
        last = modules[-1]
        if last[0] == "c" and len(last[1]) < cabinet:last[1].append(f)
        else:modules.append(("c", [f]))
    return modules


def orientation():
    """The raised orientation room west of the hangar, its balcony and stair.

    Numbers come from the approved spatial study
    (design/game/orientation-room/spatial-study.md, H = 5.04). The room's own
    equipment builds these boxes; the hangar wall split is a blockout solid.
    """
    floor, rise, going = 5.04, .18, .27
    pitch = round(math.degrees(math.atan2(rise, going)), 3)
    run = 14*going
    slope = round(math.hypot(run, 14*rise), 4)
    def flight(n, z0, y0):
        return dict(id=f"stair_flight_{n}", center=[-12.75, round(y0-7*rise, 3), round(z0+run/2, 3)],
                    pitch=pitch, length=slope, width=1.80)
    def station(uid, letter, x):
        return dict(id=uid, letter=letter, x=x, z=1.05, y=round(floor+1.45,3), radius=.55)
    return dict(
        annex=dict(x0=-36.15, x1=-14.15, z0=.2, z1=6.2, floor=floor, ceiling=9.54, wall=.2),
        # [x, y, z, yaw degrees]: facing +X down the room on the door axis, the
        # FAB-1 Supervisor Manual on its lectern within reach (eye to book about
        # 2.0 m of the 2.35 m reach), so taking it is the first thing done.
        start=[-33.6, floor+.03, 3.2, -90],
        door=dict(x0=-14.15, x1=-13.85, z0=1.7, z1=4.7, y0=floor, y1=8.54, leaf=.16, lift=3.5,
                  seconds=4.0, sensor=[-14.30, -13.70], clear_x=-13.44),
        lock=dict(housing=[-14.42, -14.15, 4.75, 6.10, 5.69, 6.99], cog_seat=[-14.434, 6.52, 5.80]),
        # Placement per models/orientation-room/placement-changes.json. Solid up to the
        # low edge of the 18° rest (sloping down toward -X); the book above stays aimable.
        lectern=dict(x=-31.96, z=2.29, size=[.5, .94, .5]),
        bench=dict(id="bench_orientation", title="Orientation bench", x0=-22.3, x1=-19.7,
                   z0=.65, z1=1.45, floor=floor, top=round(floor+.8,3),
                   stations=[station("prep5","E",-21.65), station("prep6","F",-20.35)]),
        # One drawer column and one shelf column against the south wall, before the bench.
        columns=[dict(section="orientation", face="back", type="d", families=["H-12025","OR-120",None],
                      right_end=True, label="", x0=-23.2, x1=-22.4, z0=5.6, z1=6.2, facing="north", y=floor),
                 dict(section="orientation", face="back", type="s", families=[None,"OR-110",None],
                      left_end=True, label="", x0=-22.4, x1=-21.6, z0=5.6, z1=6.2, facing="north", y=floor)],
        colour="#8fb8c8",
        # The drive cog lies on the bench between the stands, flange down.
        cog_home=dict(position=[-21.0, round(floor+.805,3), 1.2], rotation_degrees=[0,0,180]),
        lights=[[-31.0, 9.1, 3.2], [-24.0, 9.1, 3.2], [-17.0, 9.1, 3.2]],
        # The stair starts at the deck's south edge (intro placement study: moved
        # 1.30 m north, the head return and robot-manual table removed). The south
        # guard bows 0.20 outward where FAB-1 struck it; it stays continuous.
        balcony=dict(deck=[-13.85, -10.95, 1.45, 5.00], floor=floor, guard=1.10,
                     guards=[[-13.85, -10.87, 1.37, 1.45], [-10.95, -10.87, 1.45, 5.08],
                             [-11.85, -10.95, 4.96, 5.20]]),
        stair=dict(x0=-13.65, x1=-11.85, rail=.08, rise=rise, going=going, risers=14,
                   flights=[flight(1, 5.00, floor), flight(2, 10.78, round(floor-14*rise,3))],
                   landing=[8.78, 10.78, round(floor-14*rise,3)],
                   posts=[[-13.56,8.90],[-11.94,8.90],[-13.56,10.66],[-11.94,10.66]], runout=16.56),
        # The backup robot manual's emergency case on the west wall lining, facing
        # +X; the pickup point is on its pane (front X -13.52).
        case=dict(center=[-13.645, 1.30, 17.14], size=[.25, .90, .70], pane=[-13.52, 1.30, 17.14],
                  book=[-13.60, 1.30, 17.14]),
        # FAB-1's wreck: separate solid pieces [x0, x1, y0, y1, z0, z1], standing in
        # for assets/orientation-wreck.json (per-piece boxes) until it exists.
        wreck=[[-12.43, -11.45, 0, 1.20, 16.86, 17.97], [-11.42, -11.07, 0, .57, 16.66, 17.13],
               [-13.32, -12.52, 0, .66, 17.81, 18.36], [-11.65, -11.21, 0, .35, 16.21, 16.58],
               [-9.83, -9.50, 0, .25, 16.20, 16.43], [-12.17, -11.47, 0, .39, 18.04, 18.36],
               [-11.90, -11.53, 0, .24, 18.45, 18.91], [-11.37, -11.08, 0, .09, 17.19, 17.30],
               [-13.60, -13.16, 0, .10, 18.63, 19.20], [-13.13, -12.67, 0, .11, 16.96, 17.58]],
        # The west tray is recessed flush where the balcony and stair meet the wall.
        tray_recess=[1.45, 16.0],
    )


def core_rack():
    """The power core's waiting rack (core_storage.py): 23 places for its finished sub-assemblies."""
    rack = core_storage.RACK
    return dict(position=[rack["at"][0], 0, rack["at"][1]], size=[rack["size"][0], rack["height"], rack["size"][1]], facing="east",
                places=[{k: p[k] for k in ("name", "build", "position", "size", "rest", "home", "home_rotation_degrees")} for p in core_storage.rack_places()])


CHEST_LIFT = [-7.4, 0, 10.4]
# x, z and turn in degrees.
FLOOR_HOIST = [-8.40, 24.63, 90]
CHEST_LIFT_SPEC = Path(__file__).resolve().parents[3] / "models" / "rigs" / "chest-lift" / "spec.json"
CHEST_STANDS_SPEC = CHEST_LIFT_SPEC.parents[1] / "chest-stands" / "spec.json"


def chest_lift():
    """The lift the chest is built on: a frame on two screw columns over a plate that goes down with it into a pit.

    Poses and solids are the models' own (models/rigs/chest-lift/spec.json), in the lift's frame, metres. It parks
    raised, its plate closing the pit. The frame meets the plate `meet` under the frame's height."""
    spec = json.loads(CHEST_LIFT_SPEC.read_text())
    x, _, z = CHEST_LIFT
    a, b, c, d = spec["floor"]["hole"]
    up, down = spec["poses"]["up"], spec["poses"]["down"]
    solids = {name[5:]: part["space"] for name, part in spec["parts"].items() if name != "lift_pendant"}
    # The strips let into the floor are paint-thin; only the stops at their ends stand up.
    solids["ground"] = [box for box in solids["ground"] if box[3] > .05]
    inner = spec["parts"]["lift_pit"]["empty"][0]
    return dict(origin=CHEST_LIFT, hole=[r(x + a), r(x + b), r(z + c), r(z + d)], solids=solids,
                poses={name[5:]: at[:3] for name, at in up.items()}, pendant_yaw=up["lift_pendant"][3],
                head=[down["lift_head"][1], up["lift_head"][1]], meet=r(down["lift_head"][1] - down["lift_plate"][1]),
                pit=[inner[0], inner[1], inner[4], inner[5]], pit_floor=inner[2],
                ladder=dict(x=1.28, width=.36, out=[1.28, 0, -1.95]),
                speed=.12, cable=5.0)


def chest_stands():
    """The two floor stands the chest's long beams are built on (models/rigs/chest-stands/spec.json), behind the
    chest lift, flush in the floor at rest. Solids are the raised stands', in their own frame; the holes, in the
    hall's, are cut out of the drawn floor only (hangar_dressing.gd)."""
    spec = json.loads(CHEST_STANDS_SPEC.read_text())
    x, y, z = spec["place"]["hall"]
    builds = json.loads((ASSETS / "chest" / "chest-build.json").read_text())["stands"]
    return dict(origin=[x, y, z], solids=spec["solids"], rise=spec["rise"], speed=.22, builds=builds,
                pedal=dict(at=spec["pedal"]["at"], turn=spec["pedal"]["turns_about_x"]),
                holes=[[r(x + a), r(x + b), r(z + c), r(z + d)] for a, b, c, d in spec["holes"]])


def floor_hoist():
    """The floor hoist (models/rigs/chest-hoist): where it stands, what is solid of it, its travel and its loads.

    Solids are x0, x1, y0, y1, z0, z1 in the machine's frame; `mast` rises half as far as `carriage`, whose heights
    count from the hook's seat. Eyes are in the part's own frame (design/torso/chest/parts/eyes.csv less its place),
    `normal` the face they stand on; `pin`: no eyes, the lift pin through its own cross hole, so far under that face.
    `strap`: none either, a strap round it at each of `eyes`, its loop so far over that face; one alone on the hook itself. `copies`: a copy that goes in turned over hangs by the face that is then on top.
    Its home is just before rack B1, the hook low and pointing at it: joined to the rack, it is no island of its own."""
    stock = chest_storage.data()["parts"]
    foot = lambda up: dict(normal=[0, up, 0], eyes=[[.016, up * .04, .083], [.016, up * .04, .243]])
    rail = lambda up: dict(normal=[0, up, 0], eyes=[[-.195, up * .08, 0], [.195, up * .08, 0]], strap=dict(loop=.10, round=[-.08, .08, -.08, .08]))
    plate = lambda up: dict(normal=[0, up, 0], eyes=[[-.197, up * .22, 0], [.187, up * .22, 0]])
    # The two eyes on the drum stand on opposite sides of the annulus. The
    # long plates hang by the solid bridge behind the window.
    # CH-812 and CH-813 lie mouth down, so their lifting eyes share
    # the 15 degree inclination of the cup axis in chest coordinates.
    c, s = math.cos(math.pi/12), math.sin(math.pi/12)
    def petal(x, y, z):
        return [round(c*x-s*y,6), round(s*x+c*y,6), z]
    # Halfway between the eyes is the projected volume centroid. The
    # roots sit on the cast skin at the two 120 mm offsets.
    loads = {"ch-812": dict(normal=[-s,c,0], eyes=[petal(-.043164,.070517,z) for z in (-.12,.12)]),
             "ch-813": dict(normal=[-s,c,0], eyes=[petal(x,.114502,-.033458) for x in (-.154663,.085337)]),
             "ch-816": dict(normal=[-1,0,0], eyes=[[-.06,-.242,0],[-.06,.242,0]]),
             "ch-802-r": dict(normal=[-1,0,0], eyes=[[-.0125,-.18,0],[-.0125,.18,0]]),
             "ch-802-l": dict(normal=[1,0,0], eyes=[[.0125,-.18,0],[.0125,.18,0]]),
             "ch-222": dict(normal=[0, 0, 1], eyes=[[.005, -.17, .19], [.005, .17, .19]]),
             "ch-107": foot(1) | dict(copies={"CH-107__002": foot(-1)}),
             "ch-111": dict(normal=[0, 1, 0], eyes=[[0, .475, 0]], pin=.085),
             "ch-120-r": dict(normal=[0, 1, 0], eyes=[[0, .055, 0]]),
             "ch-120-l": dict(normal=[0, 1, 0], eyes=[[0, .055, 0]]),
             # The ribs' feet and knees and the spine's head: their eyes stand on the spigots and tongues.
             "ch-201": dict(normal=[0, 1, 0], eyes=[[.0514, .335, 0]]),
             "ch-204-r": dict(normal=[0, 1, 0], eyes=[[.0112, .275, 0]]),
             "ch-204-l": dict(normal=[0, 1, 0], eyes=[[-.0112, .275, 0]]),
             "ch-214": dict(normal=[0, 1, 0], eyes=[[-.15, .14, -.02], [.15, .14, -.02]]),
             # The beam's: their eyes stand on its open side.
             "ch-224": dict(normal=[0, 0, 1], eyes=[[-.16, 0, .14], [.16, 0, .14]]),
             "ch-227": plate(1) | dict(copies={"CH-227__002": plate(-1)}),
             # Round its thick end, and round the rail half's middle; the second of those goes on turned over.
             # The bracket's loop reaches the floor from the lowest hook and its slot from the highest.
             "ch-243": dict(normal=[0, 1, 0], eyes=[[-.083, .07, 0]], strap=dict(loop=.258, round=[-.07, .07, -.094, .094])),
             # By an eye on its lip.
             "ch-236": dict(normal=[0, 1, 0], eyes=[[0, .225, .03]]),
             "ch-251": rail(1) | dict(copies={"CH-251__002": rail(-1)}),
             "ch-231": dict(normal=[0, 1, 0], eyes=[[-.108, .975, -.0045], [.108, .975, -.0045]]),
             # The neck's webs and what holds its spoke.
             "ch-351": dict(normal=[0, 1, 0], eyes=[[0, .22, -.192], [0, .22, .192]]),
             "ch-352": dict(normal=[0, 1, 0], eyes=[[0, .22, 0]]),
             "ch-353": dict(normal=[0, 1, 0], eyes=[[-.192, .02, 0], [.192, .02, 0]]),
             "ch-363": dict(normal=[0, 1, 0], eyes=[[-.192, .0125, .0125], [.192, .0125, .0125]]),
             "ch-367-l": dict(normal=[0, 1, 0], eyes=[[0, .34, -.16], [0, .34, .224]]),
             "ch-367-r": dict(normal=[0, 1, 0], eyes=[[0, .34, -.16], [0, .34, .224]])}
    # A pair of temporary lifting eyes on each broad plate. The second
    # shelf and clamp half lie inverted on the skid, as they go on.
    for family in armour_stock.FLOOR:
        part = stock[family.lower()]
        if part["carry"] != "hoist":
            continue
        w, h, d = part["collision_shapes"][0]["size"]
        # The upper shelf goes in at 2.375 m. Spread the sling to
        # keep the hook below its stop through the horizontal slide.
        span = .25 if family == "CH-902-C" else .18
        x, z = chest_racks.HOIST_CENTRES.get(family, (0, 0))
        y = chest_racks.HOIST_HEIGHTS.get(family, h/2)
        def eyes(sign):
            return dict(normal=[0, sign, 0], eyes=[[x+s*span if w>d else x, sign*y, z if w>d else z+s*span] for s in (-1, 1)])
        load = loads[family.lower()] = eyes(1)
        if family in ("CH-902-C", "CH-929"):
            load["copies"] = {family+"__002": eyes(-1)}
    # Their weight is the stock's own (chest-parts.json).
    for kind, load in loads.items():
        for row in (load, *load.get("copies", {}).values()):
            row["kg"] = stock[kind]["kg"]
    # Down to where the flattest load with two eyes, the upper shelf plate on its spread sling, lies on the floor.
    return dict(home=FLOOR_HOIST, hook=[.345, 2.75], reach=1.55, stroke=.12,
                solids=dict(base=[[-.45, .45, .02, .20, -.65, .30], [-.40, .40, .18, .48, .20, .58],
                                  [-.345, -.22, .10, 1.95, -.62, -.40], [.22, .345, .10, 1.95, -.62, -.40],
                                  [-.37, .37, .95, 1.054, .54, .614],
                                  [-.37, -.33, .48, .95, .54, .61], [.33, .37, .48, .95, .54, .61], [.13, .27, .48, .78, .38, .54],
                                  [-.255, -.165, .48, 1.02, .435, .525]],
                            mast=[[-.31, .31, 1.85, 1.93, -.61, -.40]],
                            carriage=[[-.15, .15, -.10, .26, -.68, -.53], [-.05, .05, .16, .30, -1.61, -.625],
                                      [-.035, .035, -.035, .17, -1.60, -1.50]]),
                loads=loads)


def leg_holder_rail():
    """The leg rig (design/game/leg-holder-and-gantry-grip.md, Revision 3.2):
    a transfer table carrying a mastless bogie and both galleries, one outboard
    strongback per hand, a fixed tailstock portal and headstock cross-track at
    the build station, and a fixed tower at each bay stop. Holder members are in
    the left-hand leg frame (x lateral, outer side -x; y along the leg from the
    sole; z toward the rear) and mirror in x for the right hand; table, gallery,
    tailstock, headstock and tower entries are world metres."""
    station = LIMB_X
    return dict(station_x=station, lanes={"left":11.9, "right":station, "parking":22},
        home_z=14.5, bay_z=27.65, lying_y=LYING_Y, roll_axis_y=3.6, roll_stops=[0,180], dock_rise=1.2,
        # The tower carriage carries the trunnion from 0.70 (lying) to 5.30
        # (standing) as low+(stand-low)*sin(tilt), then RISE adds dock_rise.
        tilt=dict(low=.70, stand=5.30), gauge=4.20,
        table=dict(half_width=3.0, z=[10.2,18.5], thickness=.012),
        corridor=[9.5,16.5,18.5,32.4],
        # One control beside each mechanism. The bogie box rides the table's hip-end edge; each tower
        # carries its own RISE/LOWER box; the stick stays by the sole.
        controls=dict(bogie_box_offset=[2.82,0,18.3], bogie_yaw=90,
                      lever=[16.58,0,7.0], lever_yaw=0, tower_box=[-.62,0,-.62], clamp_switch=[2.10,0,-2.9]),
        holder=dict(
            stations=[2.80,6.10],
            beam=[[1.90,2.30],[1.20,6.30],[1.45,1.85]],
            trunnion=dict(y=5.10, z=1.65, box=[[2.30,2.60],[4.95,5.25],[1.50,1.80]]),
            strut=dict(x=1.80, section=.24, root_z=1.40, pivot=[.125,1.525]),
            head=dict(x=[1.68,1.95], half=.15),
            noses=[dict(y=[2.69,2.91], z=[-.14,.14]), dict(y=[5.98,6.22], z=[-.17,.11])],
            nose_x=[.80,1.68], retracted_x=[1.68,2.24],
            bogie=dict(member=[1.95,2.25], y=[.05,.40], z=[-3.0,.9], cross=[.6,.9], cross_y=[.05,.30],
                       wheel=dict(x=2.10, z=[-2.7,.3], size=[.16,.20,.28]),
                       cradles=[[3.0,3.5],[4.2,4.6]], cradle_y=[.40,.50], wall=.08, wall_top=.70)),
        # Fork on the pallet's lug pins (3.1): the faceplate is fixed at the
        # carriage's north face (z 7.40-7.60) and each arm telescopes, a 1.0 m
        # sleeve and a slide whose tip is at z 8.60 / 8.85 / 9.45 for the
        # `quill` stops OPEN / HOLD / ENGAGED (3.2). Legs are 0.24 m (|x|
        # 1.60-1.84, design 1.90).
        tailstock=dict(legs=[1.60,1.84], z=[6.8,7.6], top=6.4, crosshead=.4, carriage_half=.30, parked_axis=5.60,
                       quill=dict(open=0.0, hold=.25, engaged=.85), arm=[.95,1.15], arm_length=1.85, sleeve=1.0,
                       arm_half=.12, slide_half=.10, face=dict(half_x=1.15, half_y=.25, depth=.20)),
        headstock=dict(track_z=[19.6,20.6], parked_x=18.0, cup=dict(y=[9.00,9.75], half=.55), retract=.9,
            # Its hand wheel (the middle of its rim), turned toward the leg's ball. Its post
            # stands between the roll ring's path along the track and the aisle, clear of
            # the leg cart in the right lane, on a drive housing that passes under the ring
            # and closes up to the parked carriage (x, y, z spans).
            wheel=dict(at=[17.25,1.2,21.21], yaw=25, drive=[[17.0,17.7],[0,.34],[20.63,21.10]])),
        # Lift lugs (3.3): four eyes on the side edges at |x| 0.80-0.95, 1.45 m
        # fore and aft of the centre, tops 0.10 above the top face.
        pallet=dict(width=1.6, thickness=.15, length=3.5, centre=-.80, opening=.35, pins=[.80,1.05], pin=.12,
                    lugs=dict(x=[.80,.95], z=1.45, top=.10, length=.12)),
        galleries=dict(deck=[2.15,3.00], z=[12.0,18.1], leaf=1.65, cuts=[[2.6,3.0],[4.5,6.3]], heights=[1.50,1.50,3.20],
                       # The walkways ride telescopic rams (towers) whose heads stay
                       # under the deck; the stair is 41 degrees in today's footprint,
                       # 9 risers on open treads over a hidden ramp (rig redesign B14).
                       towers=[[12.0,12.4],[17.7,18.1]], tower_x=[2.60,3.00], thickness=.2,
                       stair=dict(x=[2.45,3.00], z=[10.25,12.0], risers=9), guard=1.1, lever=[2.55,0,17.2]),
        towers=dict(x=[3.0,4.0], z=[27.15,28.15], top=7.4, base=[3.0,6.0], base_z=[26.15,29.15], carriage=[2.60,3.00], slew=[2.45,2.60]))


def contract():
    bx, bz = HEAVY_BAY
    rack_x, rack_z = LEG_RACKS["x"], LEG_RACKS["z"]
    data = dict(
        revision=1,
        shell=dict(center=[6, 0, 15], size=[40, 25, 48], wall=.3,
                   lowest_overhead=23.0),
        bays={
            "bulky": dict(bounds=[r(bx-5.5), r(bx+5.5), r(bz-7), r(bz+5)], datum=[bx, .85, bz]),
            "limb": dict(bounds=[LIMB_X-3.5, LIMB_X+3.5, 7.8, 20.8], datum=[LIMB_X, LYING_Y, 14.5]),
            "leg_parking": dict(bounds=[20, 24, 8, 20.5], datum=[22, LYING_Y, 14.5]),
            # Arm parking is the staging area's west end; the hall's floor is the stock bay.
            "arm_parking": dict(bounds=[zones.ZONES["staging"]["rects"][0][0], r(ARM_PARKING_X+2.2), *zones.ZONES["staging"]["rects"][0][2:]], datum=[ARM_PARKING_X, 1.55, ARM_PARKING_Z]),
            "foot": dict(bounds=list(FOOT_BAY), datum=[LIMB_X, r(SOLE_Y+.8), r(6.3+FOOT_DZ)]),
            "stock": dict(bounds=list(zones.ZONES["parts_hall"]["rects"][0]), height_limit=3.2),
            "structural_stock": dict(bounds=[r(rack_x-.75), r(rack_x+8.25), r(rack_z-1), r(rack_z+5)], datum=[r(rack_x+3.75),1.85,rack_z]),
        },
        robot=dict(origin=[13, 1.4, 26], hips=[11.9, 14.1], hip_y=10.6,
                   chest_seat=[13, 12.70, 26], core_axis=[13, 13.35, 26],
                   shoulders=[[r(13+s*SHOULDER_X), 15.8, 26] for s in (-1, 1)],
                   head_base=[13, r(12.7+HEAD_Y), 26]),
        rail=leg_holder_rail(),
        foot_dispatch=dict(sole_source=pose([LIMB_X,SOLE_Y,r(7+FOOT_DZ)]),
                           sole_route=[pose([LIMB_X,SOLE_Y,r(7+FOOT_DZ)]),pose([LIMB_X,LYING_Y,r(7+FOOT_DZ)]),
                                       pose([LIMB_X,LYING_Y,9.4]),pose([LIMB_X,LYING_Y,9.4],[90,0,0])]),
        foot_storage={owner:pose([x,2,z]) for owner,(x,z) in FOOT_STORES.items()},
        # Empty pallet #1's sole frame on its rest (underside on the pad tops).
        pallet_rest=pose([PALLET_REST[0],r(PALLET_REST_TOP+.152),r(PALLET_REST[1]+.7)]),
        # Its rails: from the face of the store's legs to 0.20 past the last pads.
        pallet_rest_rails=[r(FOOT_STORES["right_foot"][1]+.7+PALLET_PADS[2][1]+.06),r(PALLET_REST[1]+.7+PALLET_PADS[2][1]+.2)],
        backpack_storage=pose([STORAGE["backpack"][0],.85,STORAGE["backpack"][1]]),
        backpack=dict(closed_rotation=[90,0,0]),
        cassette=dict(size=[2,.2,9], source_shoulder=[LIMB_X,1.55,ARM_STATION_Z],
                      parked_shoulder=[ARM_PARKING_X,1.55,ARM_PARKING_Z], saddles=[1.35,4.05,6.05],
                      transfer_bottom=CASSETTE_LIFT, folded_clamp_top=1.7),
        arm_delivery=dict(source_shoulder=[LIMB_X,1.55,ARM_STATION_Z],upend_y=9.6,
                          approach_distance=1.13,head_height=1.35,rig_overhead=23.0,
                          right_store_shoulder=[RIGHT_ARM_STORE[0],1.55,RIGHT_ARM_STORE[1]]),
        bulky_fixture=dict(datum=[bx,.85,bz], pelvis_datum=[bx,1.2,bz],
                           height_travel=.45,
                           # The rig's jaws lift .25 clear; the hip's draw back, out of its way up.
                           jaw_travel=[0,.25,0],hip_jaw_travel=[0,0,.5],
                           templates={"pelvis":pose([bx,1.2,bz]),"core":pose([bx,1.3,bz]),"backpack":pose([bx,.85,bz])},
                           # Look-demo hip as built on this rig (2026-12-20): fixed
                           # armour |X|1.81, Y±1.00 over the existing lugs and yoke.
                           pelvis_envelope=[[-1.81,-.71,-1.0],[1.81,2.22,1.0]],
                           # Panel clears that envelope by the 0.5 m coarse margin.
                           panel=[r(bx-3.4),0,r(bz-1)],source_support="bulky_fixture",source_pose=pose([bx,1.2,bz]),
                           receiver_support="pelvis_gantry",
                           locks={"yaw":[0,1.37,-.70],"lean":[.92,1.70,0]}),
        parts_hall=parts_hall(),
        core_rack=core_rack(),
        engine_stand=json.loads((ASSETS / "leg-engine" / "engine-fit.json").read_text())["stand"],
        chest_racks=chest_racks.rows(),
        chest_trestles=chest_neck.floor(),
        orientation=orientation(),
        chest_lift=chest_lift(),
        chest_stands=chest_stands(),
        floor_hoist=floor_hoist(),
        engine_bed=engine_stands.bed(),
        bell_bed=bell_lip_storage.bed(),
        engine_cart=engine_stands.cart(),
        engine_rack=engine_stands.rack(),
        engine_hand_rack=engine_stands.hand_rack(),
        mobile_platform=dict(size=[1.6,3.6], deck_size=[1.2,2.2], heights=[.45,2.4],
                             speed=.8, lift_speed=.5, parking=[MOBILE_PARKING[0],0,MOBILE_PARKING[1]]),
        crane=dict(runways=[-12.5,25.3], columns=[-7,1,19,37],
                   runway_y=23.4, bridge_y=23.15, runway_span=[-8,38],
                   console=[7.4,0,23.6], console_yaw=195, park=[8.4,20,18],
                   rear_low_x=23.7, rear_well_x=24, rear_cross_bottom=18,
                   pauldron_transit_bottom=18,
                   rear_well_bounds=[22.8,25.2,31.7,34.7],
                   arm_upend_y=9.6, arm_spreader_allowance=1.8, lane=dict(TRANSFER_LANE)),
        access=dict(levels=[8.4,20.6], floor_depth=.2, guard_height=1.1,
                    wing_roots=[[5,24],[21,24]], wing_length=8, wing_width=1.2,
                    rear_roots=[[10.0,27.95],[16.0,27.95]], rear_leaf=1.5,
                    duration=6.0),
        # chest_rear_work: the chest's rear dock, shared by the core and backpack.
        zones=["limb_station","chest_rear_work"], elevators={}, groups={}, solids=[], plates={},
    )
    # Receivers on the robot read its entries, so they move with it.
    robot = data["robot"]
    rx, rz = robot["origin"][0], robot["origin"][2]
    data["bulky_fixture"]["receiver_pose"] = pose([rx, robot["hip_y"], rz])
    data["backpack"]["hinge_seat"] = [rx, r(robot["chest_seat"][1]+HINGE_Y), r(rz+HINGE_Z)]
    data["arm_delivery"]["forward_z"] = r(rz-6.5)
    gantry_bands(data)
    for side, x, z in [("left",1.9,24.05),("right",19.6,31.0)]:
        data["elevators"][side] = dict(
            name=side, origin=[x,0,z], size=[2.6,2.6], levels=[.15,8.4,20.6],
            yaw_degrees=0, side_doors=True, shaft_size=[3.2,3.2],
            door_sides=[1,1,1] if side=="left" else [1,1,-1],
            door_center_z=0, door_width=1.5, door_call_margin=.06, guide_top=20.2,
            panel_position=[1.1 if side=="left" else -1.1,1.1,-1.12],
            # Left rear shoe stays inboard of the outer-walk guard. Both
            # right guides sit west of the car: the east shaft band overlaps
            # the retained 8.4 outer walk, so it cannot contain a through rail.
            guide_positions=[[-1.4,-1.45],[1.4,1.45]] if side=="left" else [[-1.45,-1.45],[-1.45,1.45]],
            # Landing call boxes (rig redesign C3): on the door side's guide mast
            # (None) where it reaches, else on a post standing on that landing's
            # deck at [x, z]. The masts stop at 20.2; the left 20.6 landing
            # lies north of its door, the right one south of it.
            call_posts=[None,None,[1.7,1.65]] if side=="left" else [[1.52,-.93],[1.52,-.93],[-1.7,-.93]],
            shelf=dict(id=side+"_shelf",supports=[side+"_shelf_0",side+"_shelf_1"],
                       # Surface at +.65; the full panel tops out at +1.85.
                       position=[-.25 if side=="left" else .25,.61,-1],yaw_degrees=0,size=[1.5,.08,.4],
                       two_hand_capacity=[1.45,.35,1.20],places=[-.35,.35]))

    # Fixed cross-task contract. Parentless rear anchors are world coordinates.
    data["rope_stations"] = [
        dict(id="front_l_9.3", parent="wing_left_20.6", anchor=[4.3,1.2,.75], edge="front"),
        dict(id="front_l_10.8", parent="wing_left_20.6", anchor=[5.8,1.2,.75], edge="front"),
        dict(id="front_l_11.9", parent="wing_left_20.6", anchor=[6.9,1.2,.75], edge="front"),
        dict(id="front_l_12.6", parent="wing_left_20.6", anchor=[7.6,1.2,.75], edge="front"),
        dict(id="front_r_13.4", parent="wing_right_20.6", anchor=[7.6,1.2,-.75], edge="front"),
        dict(id="front_r_14.1", parent="wing_right_20.6", anchor=[6.9,1.2,-.75], edge="front"),
        dict(id="front_r_15.2", parent="wing_right_20.6", anchor=[5.8,1.2,-.75], edge="front"),
        dict(id="front_r_16.7", parent="wing_right_20.6", anchor=[4.3,1.2,-.75], edge="front"),
        # Opposite edge of the same folding leaves, 1.70 m ahead of the inner line.
        dict(id="waist_l_11.9", parent="wing_left_20.6", anchor=[6.9,1.2,-.95], edge="front"),
        dict(id="waist_r_14.1", parent="wing_right_20.6", anchor=[6.9,1.2,.95], edge="front"),
        dict(id="rear_11.0", parent="", anchor=[11.0,21.8,28.3], edge="rear"),
        dict(id="rear_12.4", parent="", anchor=[12.4,21.8,28.3], edge="rear"),
        dict(id="rear_13.6", parent="", anchor=[13.6,21.8,28.3], edge="rear"),
        dict(id="rear_15.0", parent="", anchor=[15.0,21.8,28.3], edge="rear"),
    ]

    def group(name, parent="", at=(0,0,0), rotation=(0,0,0), **extra):
        data["groups"][name] = dict(parent=parent, **pose(at,rotation), **extra)
        return name

    def box(name, at, size, material="steel", parent="", solid=True):
        data["solids"].append(dict(id=name,parent=parent,position=list(at),size=list(size),
                                   material=material,solid=solid))

    def bounds(name,x0,x1,y0,y1,z0,z1,material="steel",parent=""):
        box(name,[(x0+x1)/2,(y0+y1)/2,(z0+z1)/2],[x1-x0,y1-y0,z1-z0],material,parent)

    def deck(name, x0,x1,z0,z1,y,guards=(),parent=""):
        bounds(name+"_floor",x0,x1,y-.2,y,z0,z1,"deck",parent)
        for edge in guards:
            a = [x0,x1,z0,z1]
            if edge == "left":a[0],a[1] = x0-.08,x0
            if edge == "right":a[0],a[1] = x1,x1+.08
            if edge == "front":a[2],a[3] = z0-.08,z0
            if edge == "rear":a[2],a[3] = z1,z1+.08
            bounds(name+"_"+edge+"_rail",a[0],a[1],y+1.02,y+1.10,a[2],a[3],"yellow",parent)
            if edge in ["left","right"]:
                for i,z in enumerate([z0+.04,z1-.04]):box(name+"_"+edge+"_post"+str(i),[(a[0]+a[1])/2,y+.51,z],[.08,1.02,.08],"yellow",parent)
            else:
                for i,x in enumerate([x0+.04,x1-.04]):box(name+"_"+edge+"_post"+str(i),[x,y+.51,(a[2]+a[3])/2],[.08,1.02,.08],"yellow",parent)

    # Shell, flush crossings, marked reservations and a single expanded crane.
    # The floor is open over the chest lift's pit (chest_lift()).
    x0,x1,z0,z1 = data["chest_lift"]["hole"]
    bounds("floor",x1,26,-.3,0,-9,39,"floor")
    bounds("floor_west",-14,x0,-.3,0,-9,39,"floor")
    bounds("floor_front",x0,x1,-.3,0,-9,z0,"floor")
    bounds("floor_rear",x0,x1,-.3,0,z1,39,"floor")
    # The west wall keeps the orientation room's doorway open; the room's door
    # leaf closes it.
    door = data["orientation"]["door"]
    bounds("wall_x-14",-14.15,-13.85,0,25,-9,door["z0"],"wall")
    bounds("wall_x-14_south",-14.15,-13.85,0,25,door["z1"],39,"wall")
    bounds("wall_x-14_sill",-14.15,-13.85,0,door["y0"],door["z0"],door["z1"],"wall")
    bounds("wall_x-14_lintel",-14.15,-13.85,door["y1"],25,door["z0"],door["z1"],"wall")
    box("wall_x26",[26,12.5,15],[.3,25,48],"wall")
    box("wall_z39",[6,12.5,39],[39.7,25,.3],"wall")
    # The wall behind the parts hall opens for each deep aisle, which runs back
    # under its own low roof.
    rooms = sorted(data["parts_hall"]["deep"], key=lambda room: room["x0"])
    x = -13.85
    for n, end in enumerate([room["x0"] for room in rooms]+[25.85]):
        if end > x:bounds("wall_z-9"+("_%d"%n if n else ""),x,end,0,25,-9.15,-8.85,"wall")
        if n < len(rooms):x = rooms[n]["x1"]
    for room in rooms:
        key, x0, x1, z0, top, w = room["aisle"], room["x0"], room["x1"], room["z0"], room["roof"], DEEP_WALL
        # Neighbours that are both deep stand back to back, like the hall's
        # aisles, with no wall between their shelving.
        walls = room["walls"]
        # Pieces stop half a millimetre short of the side wall or neighbour they
        # meet, and the wall over the opening sits 1 mm inside the wall's faces:
        # flush, rounding leaves a coplanar sliver.
        a0, a1 = x0+.0005, x1-.0005
        bounds(f"wall_z-9_over_{key}",a0,a1,top,25,-9.149,-8.851,"wall")
        bounds(f"floor_{key}",x0-w if "west" in walls else a0,x1+w if "east" in walls else a1,-.3,0,z0-w,-9,"floor")
        if "west" in walls:bounds(f"wall_{key}_west",x0-w,x0,0,top+.2,z0-w,-9.15,"wall")
        if "east" in walls:bounds(f"wall_{key}_east",x1,x1+w,0,top+.2,z0-w,-9.15,"wall")
        bounds(f"wall_{key}_back",a0,a1,0,top+.2,z0-w,z0,"wall")
        bounds(f"roof_{key}",a0,a1,top,top+.2,z0,-9.15,"dark")
    box("roof",[6,25.15,15],[40,.3,48],"dark")
    for z in [-6,2,10,18,26,34]:box("truss"+str(z),[6,24.7,z],[39.6,.4,.3])
    for key,bay in data["bays"].items():
        x0,x1,z0,z1=bay["bounds"]
        # Short corner marks leave the floor calm and never cross adjacent bays.
        for ix,x in enumerate([x0+.10,x1-.10]):
            for iz,z in enumerate([z0+.10,z1-.10]):
                dx=1 if ix==0 else -1;dz=1 if iz==0 else -1
                box(f"{key}_mark_{ix}_{iz}_x",[x+dx*.35,.006,z],[.70,.012,.035],"yellow",solid=False)
                box(f"{key}_mark_{ix}_{iz}_z",[x,.006,z+dz*.385],[.035,.012,.70],"yellow",solid=False)
    for x in data["crane"]["runways"]:
        for z in data["crane"]["columns"]:
            box(f"crane_base_{x}_{z}",[x,.12,z],[.8,.24,.8],"dark")
            box(f"crane_column_{x}_{z}",[x,11.6,z],[.4,23.2,.4])
        box(f"crane_runway_{x}",[x,23.4,15],[.4,.4,46])
    group("crane_bridge",at=[0,0,18])
    box("crane_bridge",[6.4,23.15,0],[37.8,.3,.4],parent="crane_bridge")
    group("crane_trolley",parent="crane_bridge",at=[8.4,23,0])
    box("crane_trolley",[0,0,0],[.55,.25,.5],"yellow","crane_trolley")
    # The leg rig's table, bogie, portal, headstock, galleries and towers are
    # equipment (scripts/leg_cradle.gd); the floor carries no track marks.
    chamber_storage.bed(data, box)
    bell_lip_storage.rack(box)
    # The ring and the first forefoot rail start on this table beside the jig.
    jig=foot_jig(data)
    box("foot_kit_table",jig["kit_table"]["center"],jig["kit_table"]["size"],"dark")
    # The sole support's rig-base pit under the jig: a lined well under a
    # slotted floor plate with a yellow lip. The parked support sinks into it.
    pit=jig["pit"]
    px0,px1,pz0,pz1,depth=pit["x"][0],pit["x"][1],pit["z"][0],pit["z"][1],pit["depth"]
    # The plate's underside sits 1 mm above the lip's: no coplanar sliver at the edges.
    box("foot_sole_pit_plate",[r((px0+px1)/2),.0075,r((pz0+pz1)/2)],[r(px1-px0),.009,r(pz1-pz0)],"dark",solid=False)
    for name,at,size in [("w",[px0-.04,.009,(pz0+pz1)/2],[.08,.014,pz1-pz0+.16]),("e",[px1+.04,.009,(pz0+pz1)/2],[.08,.014,pz1-pz0+.16]),
                         ("n",[(px0+px1)/2,.009,pz0-.04],[px1-px0,.014,.08]),("s",[(px0+px1)/2,.009,pz1+.04],[px1-px0,.014,.08])]:
        box(f"foot_sole_pit_lip_{name}",at,size,"yellow",solid=False)
    # The liner stops 5 cm under the floor so no face is coplanar with it.
    for name,at,size in [("w",[px0,-depth/2-.025,(pz0+pz1)/2],[.05,depth-.05,pz1-pz0-.06]),("e",[px1,-depth/2-.025,(pz0+pz1)/2],[.05,depth-.05,pz1-pz0-.06]),
                         ("n",[(px0+px1)/2,-depth/2-.025,pz0],[px1-px0-.06,depth-.05,.05]),("s",[(px0+px1)/2,-depth/2-.025,pz1],[px1-px0-.06,depth-.05,.05]),
                         ("base",[(px0+px1)/2,-depth,(pz0+pz1)/2],[px1-px0,.05,pz1-pz0])]:
        box(f"foot_sole_pit_liner_{name}",at,size,"dark",solid=False)
    # The Foot cradle draws its own kit table and pit plate (foot_cradle_look.gd):
    # these boxes stay as the table's collision and the pit's records, undrawn.
    for solid in data["solids"]:
        if solid["id"]=="foot_kit_table" or solid["id"].startswith("foot_sole_pit"):solid["hidden"]=True
    # Revision 3.3: the store's pallet stand holds pallet #2 under the foot
    # (sole datum 1.20, pallet underside 1.048); the rest beside it holds empty
    # pallet #1 on four low pads.
    for owner,frame in data["foot_storage"].items():
        bottom=r(frame["position"][1]-.8-.152)
        for n,(x,z) in enumerate(PALLET_PADS,1):
            at=[r(frame["position"][0]+x),0,r(frame["position"][2]+.7+z)]
            box(f"{owner}_store_mast_{n}",[at[0],r((bottom-.07)/2),at[2]],[.12,r(bottom-.07),.12])
            box(f"{owner}_store_pad_{n}",[at[0],r(bottom-.035),at[2]],[.30,.07,.30],"yellow")
    rest=data["pallet_rest"]["position"]
    for n,(x,z) in enumerate(PALLET_PADS,1):
        box(f"pallet_rest_pad_{n}",[r(rest[0]+x),r(PALLET_REST_TOP/2),r(rest[2]+z)],[.30,PALLET_REST_TOP,.30],"yellow")

    # The one adjustable bulky fixture, initially using pelvis bearing inserts.
    # Payload-specific contacts move with its frame; exchange is occupancy-gated
    # by the fixture controller, rather than respawning a second workstation.
    group("bulky_fixture",at=[bx,0,bz])
    group("bulky_frame",parent="bulky_fixture")
    # Only the initial pelvis inserts are fitted. Other contacts become solid
    # when module_supports selects them on the empty fixture.
    group("bulky_insert_pelvis",parent="bulky_frame",enabled=True)
    for x in [-.65,.65]:
        box(f"bulky_foot_{x}",[x,.12,.65],[.75,.24,1.8],"dark","bulky_fixture")
        box(f"bulky_screw_{x}",[x,.38,.65],[.18,.32,.18],parent="bulky_fixture")
        box(f"bulky_inner_{x}",[x,.49,.65],[.12,.18,.12],parent="bulky_frame")
        # The hip lifts straight up off these (hip.md, "Lifting the hip off";
        # hip_rig_clear_test): a saddle post on the crossbeam, inboard of the
        # socket lugs (X±.57 outward), with nothing of the hip below its head.
        sx=.44 if x>0 else -.44
        box(f"bulky_insert_{x}",[sx,1.52,.65],[.18,.10,.246],"yellow","bulky_insert_pelvis")
        box(f"bulky_pelvis_post_{x}",[sx,1.025,.65],[.14,.89,.15],parent="bulky_insert_pelvis")
        # The top jaws' columns stand behind the hip, outboard of the rear centre
        # skirt (PV-520, X±.594), a plate up each for the jaws' slide and drive.
        cx,px,gx,jx,rx=[side if x>0 else -side for side in [.755,.825,.7525,.685,.721]]
        box(f"bulky_pelvis_riser_{x}",[cx,1.02,1.14],[.12,1.56,.16],parent="bulky_insert_pelvis")
        box(f"bulky_pelvis_plate_{x}",[px,1.75,1.14],[.02,.66,.19],parent="bulky_insert_pelvis")
        box(f"bulky_pelvis_gear_{x}",[gx,2.035,1.17],[.125,.088,.12],parent="bulky_insert_pelvis")
        # The jaws slide straight back on one bar a side, over the column and
        # through the gap the rear skirts leave (X±.60..75, Y1.40..2.00).
        for z in [.55,.75]:
            key=f"bulky_jaw_pelvis_{jx}_{z}";group(key,parent="bulky_insert_pelvis",at=[jx,1.88,z])
            box(key+"_contact",[0,-.0225,0],[.13,.055,.154],"yellow",key)
        box(key+"_tongue",[r(rx-jx),.015,r(.585-z)],[.062,.02,.23],parent=key)
        box(key+"_bar",[r(rx-jx),.045,r(.965-z)],[.062,.08,.53],parent=key)
    box("bulky_crossbeam",[0,.48,.65],[1.66,.2,.24],parent="bulky_frame")
    # The core's waiting rack: two bays of open decks, a pad under each place.
    rack, (depth, tall, long) = data["core_rack"], data["core_rack"]["size"]
    x, z1 = rack["position"][0], rack["position"][2]+long/2
    decks = sorted({(p["position"][2] < rack["position"][2], p["position"][1]) for p in rack["places"]})
    for n in range(3):
        for side in (-1, 1):
            post = [r(x+side*(depth/2-.02)), r(tall/2), r(z1-(.02 if n == 0 else long-.02 if n == 2 else long/2))]
            box(f"core_rack_post_{n}_{'back' if side < 0 else 'front'}", post, [.04, tall, .04])
    for bay, y in decks:
        middle = r(z1-long/4-bay*long/2)
        box(f"core_rack_deck_{int(bay)}_{y}", [x, r(y-.02), middle], [r(depth-.09), .032, r(long/2-.05)], "dark")
    for bay in (0, 1):
        box(f"core_rack_back_{bay}", [r(x-depth/2+.02), r(tall-.04), r(z1-long/4-bay*long/2)], [.03, .06, r(long/2-.05)])
    for n, place in enumerate(rack["places"], 1):
        px, py, pz = place["position"]
        box(f"core_rack_pad_{n}", [px, r(py-.002), pz], [r(depth-.12), .004, place["size"][2]], "yellow", solid=False)
        if place["rest"] > .01:   # a block under a round piece, two under a long one
            for i, dz in enumerate([-.4, .4] if place["size"][2] > 1 else [0]):
                box(f"core_rack_block_{n}_{i}", [px, r(py+place["rest"]/2), r(pz+dz)], [.2, place["rest"], .1], "dark", solid=False)

    group("bulky_insert_core",parent="bulky_frame",enabled=False)
    for parent in ["bulky_insert_core"]:
        for x in [-.35,.35]:
            box(parent+f"_rail_{x}",[x,.65,.2],[.12,.12,1.35],parent=parent)
            for z in [-.35,.75]:
                box(parent+f"_post_{x}_{z}",[x,.785,z],[.10,.33,.12],parent=parent)
                key=parent+f"_saddle_{x}_{z}";group(key,parent=parent,at=[0,1.3,z],rotation=[0,0,135 if x<0 else -135])
                # A millimetre under the keel rails' heads (R.447): the first rail is set down on two.
                box(key+"_pad",[0,.468,0],[.065,.04,.16],"yellow",key)
    # The lid clamps over the core are models (scripts/core_clamps.gd).

    group("bulky_insert_backpack",parent="bulky_frame",enabled=False)
    group("backpack_store",at=[STORAGE["backpack"][0],0,STORAGE["backpack"][1]])
    for parent in ["bulky_insert_backpack","backpack_store"]:
        for x in [-1.18,1.18]:
            box(parent+f"_rail_{x}",[x,.76,1.4],[.10,.18,2.6],parent=parent)
            for z in [.50,2.40]:
                box(parent+f"_pad_{x}_{z}",[x,.91,z],[.10,.10,.24],"yellow",parent)
                if parent=="backpack_store":box(parent+f"_leg_{x}_{z}",[x,.34,z],[.14,.68,.24],"dark",parent)
                if parent=="bulky_insert_backpack":
                    key=f"bulky_jaw_backpack_{x}_{z}";group(key,parent=parent,at=[x,1.68,z])
                    box(key+"_contact",[0,0,0],[.08,.10,.16],"yellow",key)
                    box(key+"_link",[.14 if x>0 else -.14,0,0],[.28,.10,.10],parent=key)
                    box(key+"_back",[.24 if x>0 else -.24,-.36,0],[.10,.72,.10],parent=key)
    # The compact pack is the final insert. Its four jaws slide against
    # fixed guides on the ends of the crossbeams, even after the pack leaves.
    for z in [.50,2.40]:
        box(f"bulky_backpack_crossbeam_{z}",[0,.64,z],[2.96,.12,.16],parent="bulky_insert_backpack")
        for x in [-1.42,1.42]:
            guide_z = r(z+(-.09 if z < 1 else .09))
            box(f"bulky_backpack_guide_{x}_{z}",[x,1.09,guide_z],[.10,.78,.08],"dark","bulky_insert_backpack")
    for x in [-.65,.65]:box(f"bulky_backpack_spine_{x}",[x,.64,1.45],[.14,.12,2.06],parent="bulky_insert_backpack")
    data["plates"]["backpack_store_leg_1.18_0.5"] = "BACKPACK"

    data["plates"]["arm_park_pedestal_0.7_4.05"] = "ARM PARKING"
    # Passive arm parking and the single removable cassette start together.
    group("arm_cassette",at=[ARM_PARKING_X,0,ARM_PARKING_Z])
    for t in data["cassette"]["saddles"]:
        if t==4.05:
            for x in [-.7,.7]:box(f"arm_park_pedestal_{x}_{t}",[ARM_PARKING_X+x,.32,r(ARM_PARKING_Z+t)],[.3,.64,.4],"dark")
        else:
            for x in [-.7,.7]:
                box(f"arm_cassette_foot_{x}_{t}",[x,.32,t],[.16,.64,.24],"dark","arm_cassette")
                # Flush bearing patches leave the leg bogie's wheel route open.
                for lane,z in [(ARM_PARKING_X,ARM_PARKING_Z),(LIMB_X,ARM_STATION_Z)]:box(f"arm_cassette_floor_pad_{x}_{t}_{z}",[lane+x,-.025,r(z+t)],[.28,.05,.36],"yellow")
        box(f"arm_cassette_saddle_{t}",[0,.93,t],[1.4,.14,.24],"yellow","arm_cassette")
        box(f"arm_cassette_tie_{t}",[0,.74,t],[2,.2,.24],parent="arm_cassette")
        # Rails cover the ends of each tie. End the visual at their inner
        # faces while retaining the full authored collision member.
        data["solids"][-1]["visual_size"] = [1.6,.2,.24]
        for side in [-1,1]:
            key=f"arm_cassette_clamp_{side}_{t}"
            group(key,parent="arm_cassette",at=[side*.82,1.10,t])
            data["groups"][key].update(joint="clamp",side=side,fold_degrees=-side*90)
            box(key+"_bar",[-side*.255,0,0],[.51,.08,.12],"yellow",key)
            # The clamp foot and pivot post own the ends of the visible bar.
            data["solids"][-1]["visual_size"] = [.385,.08,.12]
            data["solids"][-1]["visual_offset"] = [side*.0075,0,0]
            box(key+"_foot",[-side*.51,0,0],[.14,.08,.12],"yellow",key)
            box(key+"_post",[side*.82,.93,t],[.10,.34,.12],parent="arm_cassette")
    # Centred under the crane's hook, midway between the lifting pads: 0.4 m past the
    # fingers, so the parts trolley gets by between the parked rig and the foot cradle.
    for x in [-.9,.9]:box(f"arm_cassette_rail_{x}",[x,.75,3.7],[.2,.2,8.3],parent="arm_cassette")
    for x in [-.9,.9]:
        for t in [1.35,6.05]:box(f"arm_cassette_lift_{x}_{t}",[x,.87,t],[.18,.04,.18],"yellow","arm_cassette")
    # The second prepared arm waits on passive structural rests. Its own
    # physical identity is later transferred onto the one shared cassette.
    group("right_arm_store",at=[RIGHT_ARM_STORE[0],0,RIGHT_ARM_STORE[1]])
    for t in data["cassette"]["saddles"]:
        box(f"right_arm_store_pad_{t}",[0,.93,t],[1.4,.14,.24],"yellow","right_arm_store")
        for x in [-.55,.55]:box(f"right_arm_store_leg_{x}_{t}",[x,.43,t],[.16,.86,.22],"dark","right_arm_store")

    # Readable source contacts in the reserved foot area. Detailed foot tooling
    # remains a later component workflow; the prepared foot uses its carrier.

    # Low portal: no crown across the rear suspension corridor.
    for x in [8.8,17.2]:
        box(f"gantry_foot_{x}",[x,.15,31.7],[1.4,.3,1.6],"dark")
        box(f"gantry_column_{x}",[x,5.25,31.1],[.6,10.5,.6])
        # A single knee between a plate on the mast's rear face and one on the
        # foot. Its local Y is the rolling direction of the steel section. It
        # runs on past the leaning end, so both flanges reach the mast.
        rise, rake, on = 2.26, .94, .32
        axis = group(f"knee_axis_{x}", at=(x, 1.39, 31.89),
                     rotation=(-math.degrees(math.atan2(rake, rise)), 0, 0))
        length = math.hypot(rise, rake)
        box(f"gantry_knee_{x}", [0, on/2, 0], [.24, length+on, .24], parent=axis)
        box(f"gantry_seat_mast_{x}", [x, 2.52, 31.422], [.40, .60, .044])
        box(f"gantry_seat_foot_{x}", [x, .322, 32.345], [.40, .044, .30])
    bounds("gantry_crosshead",8.5,17.5,10.5,11.1,30.8,31.4,"dark")
    gantry_grip(data,box,group)

    def guard_segments(name, x0, x1, z, y, openings=(), parent=""):
        # Union overlapping 0.9 m station openings (the two innermost stations
        # are only 0.7 m apart). A2 supplies the clipped-player gate barriers.
        cursor=x0
        spans=[]
        for x in sorted(openings):
            start,end=max(x0,x-.45),min(x1,x+.45)
            if start>cursor:spans.append((cursor,start))
            cursor=max(cursor,end)
        if cursor<x1:spans.append((cursor,x1))
        for i,(start,end) in enumerate(spans):
            bounds(f"{name}_rail_{i}",start,end,y+1.02,y+1.1,z-.04,z+.04,"yellow",parent)
            for j,x in enumerate([start+.04,end-.04]):
                box(f"{name}_post_{i}_{j}",[x,y+.51,z],[.08,1.02,.08],"yellow",parent)

    for side in ["left","right"]:
        left=side=="left"
        hx=5 if left else 21
        # The hinge axes stay fixed, but no full-height post passes through
        # either walking surface. The left is carried by the lift's rear guide;
        # the opposite column stands outside the far apron corner.
        if not left:
            box("wing_corner_right",[22.64,10.2,23.26],[.24,20.4,.24])
        for level in data["access"]["levels"]:
            tag=str(level)
            # Fixed brackets meet the underside, below the complete leaf swing.
            # Left bracket touches the back of the shaft guide at (3.3,25.5),
            # beyond the sliding shoes (which end at Z25.53).
            if left:
                bounds("wing_support_left_"+tag+"_shaft",3.25,5.12,level-.5,level-.2,25.57,25.77)
                bounds("wing_support_left_"+tag+"_arm",4.88,5.12,level-.5,level-.2,23.88,25.77)
            else:
                bounds("wing_support_right_"+tag+"_corner",22.52,22.76,level-.5,level-.2,23.14,24.12)
                bounds("wing_support_right_"+tag+"_arm",20.88,22.76,level-.5,level-.2,23.88,24.12)
            x0,x1=(3.5,5) if left else (21,22.5)
            apron=f"wing_hinge_{side}_{tag}"
            # A plain landing meets the plain leaf across a 20 mm seam. The
            # old through-post, cap and four small notch fillers are gone.
            # Hinge support stays below the walking surface.
            deck(apron,x0,x1,23.4,24.7,level,[])
            if not left:
                box(apron+"_right_rail",[22.54,level+1.06,24.05],[.08,.08,1.3],"yellow")
                for z in [23.44,24.66]:box(apron+"_right_post_"+str(z),[22.54,level+.51,z],[.08,1.02,.08],"yellow")
            if left:
                # The lift replaces the west guard. Guard the two ends of its
                # full-width landing instead, with the doorway unobstructed.
                guard_segments(f"hinge_front_guard_{side}_{tag}",3.22,4.8,z=23.26,y=level)
            else:
                box(f"hinge_front_guard_{side}_{tag}",[(x0+x1)/2+.35,level+1.06,23.32],[.8,.08,.08],"yellow")
            if level==8.4:
                deck(f"outer_{side}_{tag}",x0,x1,24.7,37.3,level,["rear"] if left else ["right","rear"])
                if left:
                    # The new lift doorway extends to Z24.8. Start its adjacent
                    # walk guard beyond that opening, with the deck unchanged.
                    bounds(f"outer_{side}_{tag}_left_rail",3.42,3.5,level+1.02,level+1.10,24.8,37.3,"yellow")
                    for i,z in enumerate([24.84,37.26]):
                        box(f"outer_{side}_{tag}_left_post{i}",[3.46,level+.51,z],[.08,1.02,.08],"yellow")
                # Retain the hip entrance through the vacated old lift footprint.
                link_front,link_rear=(28.5,30) if left else (27.6,29.1)
                inner_spans=[(24.7,link_front),(link_rear,37.3)] if left else [(24.7,link_front),(link_rear,30.25),(31.75,37.3)]
                for n,(z0,z1) in enumerate(inner_spans):
                    gx=x1+.04 if left else x0-.04
                    box(f"outer_inner_{side}_{tag}_{n}",[gx,level+1.06,(z0+z1)/2],[.08,.08,z1-z0],"yellow")
                deck("hip_link_"+side,5 if left else 17.8,8.2 if left else 21,link_front,link_rear,level,["front","rear"])
                # Retain the original lower outer-walk barrier.
                gate=group(f"access_gate_{side}_{tag}",at=[(x0+x1)/2,level,24.85],joint="gate",level=level,stow_x=1.6 if left else -1.6)
                box(gate,[0,.65,0],[1.5,.10,.08],"yellow",gate)
            root=group(f"wing_{side}_{tag}",at=[hx,level,24],rotation=[0,0 if left else 180,0],joint="wing",side=side,level=level)
            data["groups"][root]["motion_contacts"]=[apron+"_floor"]
            # Look-demo clearance (2026-12-20): the lower leaves' robot-side
            # edge stops 0.5 m short of the docked thighs' front (Y+1.00).
            near=.5 if level==8.4 else .6
            deck(root,.02,7.98,-.6 if left else -near,near if left else .6,0,[],root)
            open_edge="rear" if left else "front"
            # Guards keep their historic 8.4 width, but the upper rails sit
            # within the leaf's 1.2 m width (short davits protrude by .15 m).
            sign=1 if left else -1
            guard_segments(root+("_front" if left else "_rear"),.02,7.98,-sign*(.64 if level==8.4 else .56),0,[6.9] if level==20.6 else [],parent=root)
            if level==20.6:
                stations=[s for s in data["rope_stations"] if s["parent"]==root and s["anchor"][2]*sign>0]
                guard_segments(root+"_"+open_edge,.02,7.98,sign*.56,0,[s["anchor"][0] for s in stations],root)
                for station in stations:
                    x,_,z=station["anchor"]
                    box("rope_davit_"+station["id"],[x,1.2,(sign*.45+z)/2],[.10,.10,.30],"yellow",root)
                    # Jamb-mounted arms: the innermost overlapping openings
                    # share the last pier, leaving their entire 0.9 m clear.
                    pier=3.80 if x==4.3 else 5.30 if x==5.8 else 6.35
                    box("rope_davit_arm_"+station["id"],[(pier+x)/2,1.2,sign*.50],[x-pier+.10,.10,.10],"yellow",root)
                    # End at the pier and davit faces. Two neighbouring arms
                    # share the last pier; the longer arm starts beyond the
                    # first davit, which already covers the intervening span.
                    start = 6.95 if x == 7.6 else pier + .05
                    end = x - .05
                    data["solids"][-1]["visual_size"] = [end-start,.10,.10]
                    data["solids"][-1]["visual_offset"] = [(start+end)/2-(pier+x)/2,0,0]
                for i,x in enumerate([3.80,5.30,6.35]):
                    box(root+"_davit_pier_"+str(i),[x,.6,sign*.50],[.10,1.2,.10],"yellow",root)
                    # Rail jambs meet these piers. Recess the visual slightly
                    # at their shared faces while retaining the support solid.
                    data["solids"][-1]["visual_size"] = [.08,1.19,.08]
                    data["solids"][-1]["visual_offset"] = [0,.005,0]
                # The gate is on the outside rail. Keep the davit below the diagonal tie.
                outer = next(s for s in data["rope_stations"] if s["parent"]==root and s["anchor"][2]*sign<0)
                x,_,z = outer["anchor"]
                box("rope_davit_"+outer["id"],[x,1.2,-sign*.80],[.10,.10,.30],"yellow",root)
                box("rope_davit_arm_"+outer["id"],[x-.275,1.2,-sign*.60],[.65,.10,.10],"yellow",root)
                box(root+"_outer_pier",[x-.55,.575,-sign*.60],[.10,1.15,.10],"yellow",root)
                # Like the inner piers, recess only the drawing where it
                # meets the jamb. Keep the head flush against the arm.
                data["solids"][-1]["visual_size"] = [.10,1.14,.10]
                data["solids"][-1]["visual_offset"] = [0,.005,0]
                box(root+"_mast",[.30,.825,-sign*.50],[.12,1.65,.12],parent=root)
                tie=group(root+"_tie",parent=root,at=[3.90,1.40,-sign*.50],rotation=[0,0,math.degrees(math.atan2(-.50,7.2))])
                box(root+"_tie_member",[0,0,0],[math.hypot(7.2,.50),.08,.08],parent=tie)
            else:
                # Fingers stand 0.5 m outboard of the docked thighs' outer
                # faces (|X|2.25) and extend to meet the shortened leaf edge.
                finger=group(f"finger_{side}_{tag}",parent=root,at=[4.05,0,0],joint="finger",extension=1.1,side=side,level=level)
                deck(finger,0,1.2,-.6,.6,0,[],finger)
                # Look-demo clearance (2026-12-20): the rear leaves hinge at
                # |X|3.0 so the opened outer leaf stands 0.55 m outboard of a
                # rising thigh (|X|2.25); robot-side edges stop 0.5 m behind
                # the docked thighs (Y−1.00).
                leaf=data["access"]["rear_leaf"]
                a,b=(8.2,r(13-3.0)) if left else (r(13+3.0),17.8)
                deck(f"hip_apron_{side}",a,b,27.35,30.1,level,["rear"])
                outer=group("rear_outer_"+side,at=[b if left else a,level,27.95],rotation=[0,0 if left else 180,0],joint="rear_outer",side=side,level=level)
                near=(-.45,.6) if left else (-.6,.45)
                deck(outer,.01,leaf,near[0],near[1],0,[],outer)
                inner=group("rear_inner_"+side,parent=outer,at=[leaf,.1,0],joint="rear_inner",side=side,level=level)
                deck(inner,0,r(leaf-.01),near[0],near[1],-.1,[],inner)
                for parent in [outer,inner]:
                    guard=group(parent+"_guard",parent=parent,joint="rear_guard",level=level)
                    box(guard,[leaf/2,.55,.64 if left else -.64],[leaf,1.1,.08],"yellow",guard)

    # Rear walkway: posts from the floor, never roof hangers. Shift the west
    # support just inboard of the retained 8.4 walk/guard (X<=5.08).
    deck("rope_exit",5,16.5,30.3,31.7,20.6,[])
    guard_segments("rope_exit_front",5,16.5,30.26,20.6,[11,12.4,13.6,15])
    guard_segments("rope_exit_rear",5,16.5,31.74,20.6)
    box("rope_exit_west_post",[5.24,10.2,31],[.24,20.4,.24])
    # 1.5 m square landing at the east end, from X16.5 to the shaft X18.
    deck("rope_exit_landing",16.5,18,30.25,31.75,20.6,["rear"])
    for z in [29.55,32.45]:box("rope_exit_lift_post_"+str(z),[17.90,10.1,z],[.20,20.2,.20])
    box("rope_exit_lift_header",[17.90,20.1,31],[.20,.20,3.10])
    box("rope_exit_support",[17.3,20.3,31],[1.8,.2,.8])

    # Fixed upper sides close the perimeter. At the rear-right corner the
    # route turns in front of the elevator shaft, so it stays connected while
    # the car is on a lower floor. Keep the existing rear rappel anchors.
    deck("rope_side_left",3.5,5,24.7,31.7,20.6,["rear"])
    bounds("rope_side_left_outer_rail",3.42,3.5,21.62,21.7,24.8,31.7,"yellow")
    for i,z in enumerate([24.84,28.25,31.66]):
        box("rope_side_left_outer_post_"+str(i),[3.46,21.11,z],[.08,1.02,.08],"yellow")
    bounds("rope_side_left_inner_rail",5,5.08,21.62,21.7,24.7,30.3,"yellow")
    for i,z in enumerate([24.74,27.5,30.26]):
        box("rope_side_left_inner_post_"+str(i),[5.04,21.11,z],[.08,1.02,.08],"yellow")
        if i == 2:data["solids"][-1]["hidden"] = True  # Shared exit-front post.
    deck("rope_side_right",21,22.5,24.7,29.2,20.6,["right"])
    bounds("rope_side_right_inner_rail",20.92,21,21.62,21.7,24.7,27.7,"yellow")
    for i,z in enumerate([24.74,27.66]):
        box("rope_side_right_inner_post_"+str(i),[20.96,21.11,z],[.08,1.02,.08],"yellow")
        if i == 1:data["solids"][-1]["hidden"] = True  # Shared corner post.
    deck("rope_corner_right",16.5,21,27.7,29.2,20.6,["front"])
    deck("rope_link_right",16.5,18,29.2,30.25,20.6,[])
    bounds("rope_corner_right_inner_rail",16.42,16.5,21.62,21.7,27.7,30.3,"yellow")
    for i,z in enumerate([27.74,30.26]):
        box("rope_corner_right_inner_post_"+str(i),[16.46,21.11,z],[.08,1.02,.08],"yellow")
        if i == 1:data["solids"][-1]["hidden"] = True  # Shared exit-front post.
    guard_segments("rope_corner_right_shaft",17.9,22.5,29.24,20.6)
    # Inset this guard 0.1 m to clear the lift's projecting sliding sleeve.
    bounds("rope_link_right_shaft_rail",17.9,17.98,21.62,21.7,29.24,30.25,"yellow")
    for i,z in enumerate([29.28,30.21]):
        box("rope_link_right_shaft_post_"+str(i),[17.94,21.11,z],[.08,1.02,.08],"yellow")
    # Longitudinal girders connect the new runs to the supported front and
    # rear landings, all beneath the deck and clear of lift-car travel.
    bounds("rope_side_left_support",4.8,5.2,20.1,20.4,24,31.7)
    bounds("rope_side_right_support",21,21.4,20.1,20.4,24,28.7)
    bounds("rope_corner_right_support",17.6,21.4,20.1,20.4,28.5,28.9)
    bounds("rope_link_right_support",17.6,18,20.1,20.4,28.5,31.4)
    for station in data["rope_stations"]:
        if station["edge"]=="rear":
            x=station["anchor"][0]
            box("rope_boom_"+station["id"],[x,21.8,29.3],[.12,.12,2],"yellow")
            box("rope_boom_pier_"+station["id"],[x-.52,21.2,30.36],[.12,1.2,.12],"yellow")
            box("rope_boom_arm_"+station["id"],[x-.26,21.8,30.3],[.64,.12,.12],"yellow")
            # The pier and boom occupy both ends of the arm; draw the arm
            # only between them, preserving its full collision box.
            data["solids"][-1]["visual_size"] = [.40,.12,.12]

    # Fixed flush thresholds stop .02 m short of each car. Landing width is
    # 1.5 m, including .1 m extensions at the narrower left hinge aprons.
    for level in data["access"]["levels"]:
        deck("lift_left_"+str(level)+"_landing",3.22,3.5,23.30,24.80,level,[])
        # The side walkway already covers the rear extension at both levels.
        # A second plate there creates overlapping coplanar walking surfaces.
        deck("lift_left_"+str(level)+"_landing_front",3.5,4.8,23.30,23.4,level,[])
    deck("lift_right_8.4_landing",20.92,21,30.25,31.75,8.4,[])
    deck("lift_right_20.6_landing",18,18.28,30.25,31.75,20.6,[])

    # Rendered joints have distinct sections while physics retains the authored
    # envelopes. Telescoping plates must not share their host's top/side planes.
    for entry in data["solids"]:
        name=entry["id"]
        sx,sy,sz=entry["size"]
        # Visible structural members end at the adjoining member's face. Keep
        # the authored physics boxes whole for equipment sweeps and support.
        ranges = {}
        if name.startswith("wing_support_left_") and name.endswith("_arm"): ranges[2] = (23.88,25.57)
        if name.startswith("wing_support_right_") and name.endswith("_corner"): ranges[2] = (23.38,24.12)
        if name.startswith("wing_support_right_") and name.endswith("_arm"): ranges[0] = (20.88,22.52)
        if name == "rope_side_left_support": ranges = {0:(4.8,5.02),2:(25.77,31.7)}
        if name == "rope_side_right_support": ranges[2] = (24.12,28.7)
        if name == "rope_corner_right_support": ranges[0] = (17.6,21.0)
        if name == "rope_link_right_support": ranges = {0:(17.6,17.78),2:(28.9,30.6)}
        if name == "rope_exit_lift_header": ranges[2] = (29.65,32.35)
        # Horizontal guards stop at their perpendicular neighbours at corners.
        if name.startswith("hinge_front_guard_left_") and name.endswith("_rail_0"): ranges[0] = (3.48,4.8)
        if name.startswith("hip_link_left_") and name.endswith("_rail"): ranges[0] = (5.08,8.2)
        if name.startswith("hip_link_right_") and name.endswith("_rail"): ranges[0] = (17.8,20.92)
        if name == "rope_exit_front_rail_0": ranges[0] = (5.08,10.55)
        if name == "rope_exit_front_rail_4": ranges[0] = (15.45,16.42)
        if name == "rope_corner_right_front_rail": ranges[0] = (16.5,20.92)
        if name == "rope_corner_right_shaft_rail_0": ranges[0] = (17.98,22.5)
        if name == "rope_corner_right_shaft_post_0_0": ranges[2] = (29.20,29.24)
        if ranges:
            size = entry["size"].copy()
            offset = [0,0,0]
            for axis,(start,end) in ranges.items():
                size[axis] = end-start
                offset[axis] = (start+end)/2-entry["position"][axis]
            if name.startswith("hinge_front_guard_left_") and name.endswith("_rail_0"):
                # The folding wing passes this crossing at the open stop.
                # A small visible height step prevents coincident top/bottom
                # faces while leaving the barrier collider at its authored pose.
                offset[1] = .004
            entry["visual_size"] = size
            entry["visual_offset"] = offset
        if name.startswith("finger_") and name.endswith("_floor"):
            inset=.016 if name.startswith("finger_middle_") else .008
            entry["visual_size"]=[sx-inset,sy-inset,sz-inset]
            entry["visual_offset"]=[0,-.008 if name.startswith("finger_middle_") else .008,0]
        elif name.startswith("wing_") and not name.startswith("wing_hinge_") and name.endswith("_floor"):
            entry["visual_size"]=[sx,sy-.012,sz]
        elif name.startswith("rear_inner_") and name.endswith("_guard"):
            entry["visual_size"]=[sx-.012,sy-.012,.06]
        elif name.startswith("bulky_jaw_") and (name.endswith("_link") or name.endswith("_arm")):
            entry["visual_size"]=[sx-.008,sy-.014,sz-.012]
        elif name.startswith("bulky_inner_"):
            entry["visual_size"]=[sx,sy-.012,sz]
        elif name.startswith("bulky_backpack_crossbeam_"):
            entry["visual_size"]=[sx-.012,sy-.012,sz-.012]
        elif name.startswith("bulky_backpack_guide_"):
            # Down to the visible beam top, six millimetres below its collider.
            entry["visual_size"]=[sx,sy+.006,sz]
            entry["visual_offset"]=[0,-.003,0]
        if entry["id"].startswith("arm_cassette_floor_pad_"):
            entry["visual_offset"]=[0,.004,0]
    from author_pauldrons import stores
    stores(data)
    return data


# --- Gantry hip grip (design/game/leg-holder-and-gantry-grip.md, Part 2) -----
# The gantry carries the hip by the PV-100 horns at the socket housings' rear
# outer corners, through the window the rear skirts leave open. Robot (X right,
# Y forward, Z up) maps to world (ox+X, oy+Z, oz−Y). Per side: an arm from the
# crosshead (structure), a bearing head and a nose under the horn (contact,
# with its locating dowel), a bracket for the forward tension post, two posts,
# two pin-locked hooks and two handle levers under the arm. One handle stroke
# pulls the hook's pin, lifts the hook 0.10 m, swings it 90° rearward about its
# post and drops the pin (module_supports.frames_at). Groups `gantry_jaw_*` keep
# the jaw ids the gantry controller and saves already use. Only the hook groups
# carry a `joint` ("clamp"): the access fronts pose every other jointed group.
GRIP = dict(
    arm=dict(x=(1.66, 2.10), y=(-1.50, -4.80), z=(9.25, 9.57)),
    head=dict(x=(1.66, 2.10), y=(-.85, -1.50), z=(9.25, 9.57)),
    nose=dict(x=(1.66, 1.80), y=(-.47, -.85), z=(9.41, 9.57)),
    bracket=dict(x=(1.80, 2.10), y=(-.58, -.85), z=(9.41, 9.57)),
    dowel=dict(x=(1.70, 1.76), y=(-.605, -.665), z=(9.57, 9.60)),
    # Hook posts (Ø.08, to Z 10.05) and the hold-down faces on the horn tops.
    hooks=[dict(name="fore", post=(1.94, -.62), handle_y=-1.55), dict(name="aft", post=(2.06, -.80), handle_y=-1.75)],
    post=.08, post_top=10.05, horn_top=9.83, hook_tip_x=1.70, hook_size=(.10, .12),
    # The pin sits .08 from the post axis; keepers are .05 wide; the hook
    # lifts .10 before it swings (module_supports.gd HOOK_LIFT).
    pin_at=.08, keeper=.05, hook_lift=.10,
    handle_x=1.90, handle_top=9.25, handle_size=(.10, .25, .10),
)


## The hip rides rearward 1.30 m above its gantry seat, then descends
## vertically: only the horns come down over the noses (Revision 3, H6).
HIP_APPROACH = 1.30


def hip_delivery_plan(source, receiver):
    from crane_routes import plan, up
    carry = r(receiver[1]+HIP_APPROACH-source[1])
    return plan(source, receiver, lift=[up(carry)], approach=[up(HIP_APPROACH), up(.12), [0, 0, 0]], order="xz")


def gantry_grip(data, box, group):
    ox, oy, oz = data["robot"]["origin"]

    def robot_box(name, b, material="steel", parent="", s=1):
        x0, x1 = sorted((ox+s*b["x"][0], ox+s*b["x"][1]))
        z0, z1 = sorted((oz-b["y"][0], oz-b["y"][1]))
        box(name, [r((x0+x1)/2), r(oy+(b["z"][0]+b["z"][1])/2), r((z0+z1)/2)], [r(x1-x0), r(b["z"][1]-b["z"][0]), r(z1-z0)], material, parent)

    for side, s in (("l", -1), ("r", 1)):
        robot_box(f"gantry_arm_{side}", GRIP["arm"], s=s)
        robot_box(f"gantry_bearing_{side}_head", GRIP["head"], s=s)
        robot_box(f"gantry_bearing_{side}_nose", GRIP["nose"], "yellow", s=s)
        robot_box(f"gantry_bearing_{side}_bracket", GRIP["bracket"], s=s)
        robot_box(f"gantry_bearing_{side}_dowel", GRIP["dowel"], "yellow", s=s)
        inboard = -s
        half = GRIP["post"]/2
        for hook in GRIP["hooks"]:
            px, py = hook["post"]
            key = f"gantry_jaw_{side}_{hook['name']}"
            robot_box(key+"_post", dict(x=(px-half, px+half), y=(py+half, py-half), z=(GRIP["nose"]["z"][1], GRIP["post_top"])), s=s)
            # Keepers take the captive pin: a lug on the post under the closed
            # finger root, and a block on the bracket behind the post, clear of
            # the closed boss and topped at the lifted, open hook's underside.
            pin, lug, top = GRIP["pin_at"], GRIP["keeper"], GRIP["horn_top"]
            robot_box(key+"_keeper", dict(x=(px-pin-lug/2, px-half), y=(py+lug/2, py-lug/2), z=(top-.10, top)), s=s)
            robot_box(key+"_keeper_open", dict(x=(px-lug/2, px+lug/2), y=(py-GRIP["hook_size"][1]/2, py-pin-.02), z=(GRIP["nose"]["z"][1], top+GRIP["hook_lift"])), s=s)
            # Hook frame on the post axis at the hold-down face; the finger
            # points inboard over the horn top to its tip at |X| 1.70.
            group(key, at=[r(ox+s*px), r(oy+GRIP["horn_top"]), r(oz-py)], joint="clamp", side=s)
            height, width = GRIP["hook_size"]
            # The boss wraps the post's inboard side, 0.01 short of its outer
            # face (a flush face would z-fight with the post's).
            box(key+"_boss", [r(inboard*.015), r(height/2), 0], [.09, height, width], "yellow", key)
            reach = r(px-GRIP["hook_tip_x"]-.06)
            box(key+"_finger", [r(inboard*(.06+reach/2)), r(height/2), 0], [reach, height, width], "yellow", key)
            # The captive pin drops through the finger root 0.05 into a keeper.
            group(key+"_pin", parent=key, at=[r(inboard*GRIP["pin_at"]), 0, 0])
            box(key+"_pin_rod", [0, .035, 0], [.03, .17, .03], "dark", key+"_pin")
            # The handle lever hangs under the arm and swings outboard with
            # the stroke; the closed rear 8.4 m leaves are its standing place.
            group(key+"_lever", at=[r(ox+s*GRIP["handle_x"]), r(oy+GRIP["handle_top"]), r(oz-hook["handle_y"])])
            hx, hy, hz = GRIP["handle_size"]
            box(key+"_handle", [0, r(-hy/2), 0], [hx, hy, hz], "yellow", key+"_lever")


def gantry_bands(data):
    """Crane hold bands for the gantry fronts, placed from the front wings.

    upper_band: the folding upper leaves' plan band; cables crossing it hold the
    crane until the upper front opens. lower_swing_bands: conservative unions of
    101 sampled lower-front poses (wing/guard sweep, shallow fingers, rear
    folds), as offsets from the front's centre. Separate heights let a seated
    arm clear the fingers by 61 mm; the rear band starts behind its Z26.68 aft
    edge. Re-measure them if the lower front's shape changes.
    """
    access = data["access"]
    roots = access["wing_roots"]
    half = access["wing_width"]/2
    cx = sum(root[0] for root in roots)/len(roots)
    cz = roots[0][1]
    x0 = min(root[0] for root in roots)-half
    x1 = max(root[0] for root in roots)+half
    access["upper_band"] = dict(position=[r(x0), 0, r(cz-.95)],
                                size=[r(x1-x0), data["shell"]["size"][1], r(.95+half)])
    swing = [([-9.51, 8.19, -8.02], [19.02, 1.32, 8.93]),
             ([-8.61, 8.19, -5.85], [17.22, .22, 7.66]),
             ([-3.31, 8.19, 3.34], [6.62, 1.80, 1.30])]
    access["lower_swing_bands"] = [dict(position=[r(cx+at[0]), at[1], r(cz+at[2])], size=size) for at, size in swing]


def audit(data):
    # Sole pallet #1 carries the FA-02 foot: its plate covers every sole pad,
    # and the store's stand and the rest's pads sit under the plate (plan §6).
    pallet=data["rail"]["pallet"]
    half_x,half_z,centre=pallet["width"]/2,pallet["length"]/2,pallet["centre"]
    for u in SOLE_PARTS:
        lo,hi=fs.bounds_source(u)
        assert -half_x<=lo[0] and hi[0]<=half_x and centre-half_z<=lo[2] and hi[2]<=centre+half_z, ("pallet plate", u)
    for x,z in PALLET_PADS:
        assert abs(x)<half_x and centre-half_z<z<centre+half_z, ("pallet pad", x, z)
    # The crane lowers the empty pallet past the right foot's, end to end.
    apart=PALLET_REST[1]-FOOT_STORES["right_foot"][1]-pallet["length"]
    assert apart>=.5, ("empty pallet comes down too near the right foot's", apart)
    ids=[record["id"] for record in data["solids"]]
    assert len(ids)==len(set(ids)), "Duplicate geometry identity"
    for record in data["solids"]:
        assert all(v>0 for v in record["size"]), record
        assert not record["parent"] or record["parent"] in data["groups"], record
    for name,record in data["groups"].items():
        ancestors={name}
        while record["parent"]:
            assert record["parent"] not in ancestors, "Cyclic equipment frame"
            ancestors.add(record["parent"])
            record=data["groups"][record["parent"]]
    assert data["rail"]["lying_y"]==LYING_Y
    # The trunnion lands at the bay z so the standing leg docks at the robot's Z.
    assert abs(data["rail"]["bay_z"]-data["rail"]["holder"]["trunnion"]["z"]-data["robot"]["origin"][2])<1e-9
    assert len(data["elevators"])==2
    assert [key for key in data["bulky_fixture"]["templates"]
            if data["groups"]["bulky_insert_"+key]["enabled"]] == ["pelvis"]


# FA-02 foot parts the jig's clamps and the sole support work against
# (sources.json bounds, source space; the plan's §6 data).
REAR_RAILS = ["FA-100__001", "FA-100__002"]
FORE_RAILS = ["FA-104__001", "FA-104__002"]
SOLE_PARTS = ["FA-300__001", "FA-301__001", "FA-302__001", "FA-302__002", "FA-303__001", "FA-303__002",
              "FA-304__001", "FA-304__002"]
JAW_GAP = .012       # closed jaws stand this far off the outermost part in their boxes
BEAM_GAP = .01       # beams' inner faces clear the sole carriers and pads by this
STOW_CLEARANCE = .10  # the stowed carriage keeps this off the toe cap (A03)


def half_width(ids):
    """Largest |x| of the parts' source boxes."""
    return max(max(-fs.bounds_source(u)[0][0], fs.bounds_source(u)[1][0]) for u in ids)


# Families fitted after the rear clamps open (the armour); every other foot
# part can be in the jig while the rear jaws are closed.
OPEN_CLAMP_FAMILIES = ("FA-400", "FA-401-L", "FA-402", "FA-403-L", "FA-404-L", "FA-405")


# The core prop (build design: "three flat pads under the ring and one under
# the adapter"), in the prop's frame: x and z across the foot (source axes,
# centred under the ring), y up from the highest post top. It rises through
# FA-103-L's two cross beams under the ring (|z| < 0.18) and between the rear
# rails' inner lugs (|x| < 0.325), so every piece stays inside that opening. Two posts land on
# the ring's side members (Z940) and two on the rear of its roll stop ears
# (Z820), clear of the stops that bolt under the ears' front; the centre post
# lands under FA-201's roll tab, between the stops. Posts (x, z, size x, size z):
RING = "FA-200__001"
ADAPTER = "FA-201__001"
RING_POSTS = [(-.305, -.1, .02, .04), (.305, -.1, .02, .04), (-.1, .12, .03, .03), (.1, .12, .03, .03)]
ADAPTER_POST = (0, 0, .03, .06)
PROP_PLATE = dict(center=(0, .0075), size=(.63, .04, .265))   # x and z of its centre; size
PROP_PLATE_TOP = .695         # foot source y of the plate top at the pin line
PROP_COLUMN = .25
PROP_CLEAR = .01              # the prop stays this far off every other part
PROP_PREP = .25               # PREP is this far above the pin line
FOOT_CENTER_Y = .8            # workshop_world.gd FOOT_CENTER: the foot body origin in source space
# Parts fitted only after the prop retracts (D04): the sole, armour, junction box and wiring.
AFTER_PROP = ("FA-3", "FA-40", "FA-6")
# Parts in the foot when the prop first rises to PREP (K01): the frame, cradle and pitch stops.
BEFORE_RING = ("FA-100", "FA-101", "FA-102", "FA-103", "FA-107")


def lowest_in(uid, x, z, sx, sz):
    """Lowest source y of a part's own surface over the column x±sx/2, z±sz/2."""
    fit = fs.fitted_box(uid, [x-sx/2, -1.0, z-sz/2], [x+sx/2, 3.0, z+sz/2], source=True)
    assert fit, (uid, x, z)
    return fit[0][1]


def prop_pads(home_y):
    """(post-top height in foot source space at the pin line, the prop's boxes
    in its frame, the column's top): each post's top meets the underside it
    holds."""
    tops = [lowest_in(RING, *post) for post in RING_POSTS]
    contact = max(tops)
    adapter_top = lowest_in(ADAPTER, *ADAPTER_POST)
    plate_top = PROP_PLATE_TOP-contact
    (px, pz), (sx, sy, sz) = PROP_PLATE["center"], PROP_PLATE["size"]
    pads = [dict(center=[px, r(plate_top-sy/2), pz], size=[sx, sy, sz])]
    for (x, z, wx, wz), top in [*zip(RING_POSTS, tops), (ADAPTER_POST, adapter_top)]:
        top -= contact
        assert top-plate_top > .02, ("post too short", x, z)
        assert abs(x)+wx/2 <= px+sx/2 and abs(z-pz)+wz/2 <= sz/2, ("post off the plate", x, z)
        pads.append(dict(center=[x, r((top+plate_top)/2), z], size=[wx, r(top-plate_top), wz]))
    column_top = r(plate_top-sy)
    column = dict(center=[0, column_top-1.0, 0], size=[PROP_COLUMN, 2.0, PROP_COLUMN])
    # Swept from RETRACTED to the pin line (and back at D04), the prop meets
    # only the undersides it holds: every other part fitted while it stands
    # stays PROP_CLEAR away. Swept on up to PREP (K01), it clears the frame,
    # cradle and pitch stops already in the foot.
    retracted = -home_y+FOOT_CENTER_Y   # foot source y of the frame at RETRACTED (prop height 0)
    def owner_family(u):
        return fs.fam(fs.owner(u)) if fs.is_hardware(u) and fs.owner(u) else fs.fam(u)
    def meets(lo, hi, ids):
        lo, hi = [c-PROP_CLEAR for c in lo], [c+PROP_CLEAR for c in hi]
        for u in ids:
            bl, bh = fs.bounds_source(u)
            if any(bh[k] < lo[k] or bl[k] > hi[k] for k in range(3)):
                continue
            if fs.fitted_box(u, lo, hi, source=True):
                return u
        return None
    standing = [u for u in fs.ids() if u not in (RING, ADAPTER) and not owner_family(u).startswith(AFTER_PROP)]
    early = [u for u in fs.ids() if owner_family(u).startswith(BEFORE_RING) or owner_family(u) == "FA-230" and fs.num(fs.owner(u) or u) <= 2]
    for pad in pads+[column]:
        lo = [pad["center"][k]-pad["size"][k]/2 for k in range(3)]
        hi = [pad["center"][k]+pad["size"][k]/2 for k in range(3)]
        down = ([lo[0], lo[1]+retracted, lo[2]], [hi[0], hi[1]+contact, hi[2]])
        hit = meets(*down, standing)
        assert hit is None, ("core prop meets", hit, pad)
        for u in (RING, ADAPTER):
            fit = fs.fitted_box(u, down[0], [down[1][0], down[1][1]-.001, down[1][2]], source=True)
            assert fit is None, ("core prop cuts into", u, pad, fit)
        hit = meets([lo[0], lo[1]+contact, lo[2]], [hi[0], hi[1]+contact+PROP_PREP, hi[2]], early)
        assert hit is None, ("core prop meets on its way to PREP", hit, pad)
    return contact, pads, column_top


def reach_in(lo, hi):
    """Largest |x| of any foot part's own surface (clipped mesh) inside the
    source-space box lo..hi, taking parts fitted while the rear jaws are closed."""
    reach = 0.0
    for u in fs.ids():
        if fs.fam(u) in OPEN_CLAMP_FAMILIES:
            continue
        bl, bh = fs.bounds_source(u)
        if any(bh[k] < lo[k] or bl[k] > hi[k] for k in range(3)):
            continue
        fit = fs.fitted_box(u, lo, hi, source=True)
        if fit:
            reach = max(reach, -fit[0][0], fit[1][0])
    return reach


def foot_jig(data):
    """The foot rig's build jig (FA-02 build design): an engine-stand roll head
    1.2 m beyond the toe, two cantilevered clamp beams, rear and toe jaws, a toe
    carriage and a core prop. Coarse boxes; world metres. The foot body sits at
    the sole support's handover pose, axis at foot Z600.

    The jaws and beams stand off the FA-02 frame (fa02-identity-switch-plan.md
    §6): the closed rear and toe jaws JAW_GAP off the rear and forefoot rails'
    outer faces, the beams BEAM_GAP outside the sole carriers and pads and no
    wider than sole pallet #1, whose lift lugs rise LUG_GAP beside them at
    handover. The carriage's JOINED and BUILD stops are unchanged; STOW keeps
    STOW_CLEARANCE off the FA-02 toe cap, which reaches 0.26 m further forward
    than FA-01's.

    The clamp beams spring up on end about a hinge on the head's yoke (rig
    redesign foot.md, B3): `hinge` is its line (world y, z), `ram_x` each
    spring strut's plane out from the centreline (west, east) and `horn` the
    box of each yoke horn with its strut (world y0, y1, z0, z1). `ring` is the slewing ring on the head's heel-side face: its radius
    and depth, and its drive on top (half width, world y0, y1, and z0, z1
    ahead of the face)."""
    dz=FOOT_DZ
    home=[LIMB_X,r(SOLE_Y+.8),r(6.3+dz)]
    axis_y=r(SOLE_Y+.6)
    jaw_size=[.1,.22,.22]
    rear_jaw_y=-.26
    rear_jaw_z=[r(6.0+dz),r(7.3+dz)]
    # The closed rear jaws stand JAW_GAP off whatever reaches furthest out in
    # their boxes while they are closed: the rails' outer faces, and at the
    # forward station FA-102's end brackets (|x| 0.670 over Y 320-450).
    sole_z=r(home[2]+.7)               # world z of the foot's source origin (root offset z -0.7)
    jaw_lo_y=axis_y-SOLE_Y+rear_jaw_y-jaw_size[1]/2
    reach=max(max(reach_in([sign*.4 if sign>0 else -1.2,jaw_lo_y,z-sole_z-jaw_size[2]/2],[1.2 if sign>0 else -.4,jaw_lo_y+jaw_size[1],z-sole_z+jaw_size[2]/2])
                  for sign in (-1,1)) for z in rear_jaw_z)
    assert reach>=half_width(REAR_RAILS)-1e-6, reach
    rear_jaw_x=round(reach+JAW_GAP+jaw_size[0]/2,3)
    toe_jaw_x=round(half_width(FORE_RAILS)+JAW_GAP+jaw_size[0]/2,3)
    beam_in=half_width(SOLE_PARTS)+BEAM_GAP
    # The beams slide up past the pallet's lift lugs when they tip: 5 mm a side.
    LUG_GAP=.005
    beam_out=data["rail"]["pallet"]["width"]/2-LUG_GAP
    assert beam_out-beam_in>=.08, ("clamp beams too narrow between the sole and the pallet lugs", beam_in, beam_out)
    beam_size=[round(beam_out-beam_in,3),.16]
    beam_x=round((beam_in+beam_out)/2,4)
    # The carriage bar spans the beams, ending 0.04 beyond their centrelines.
    bar=[round(2*(beam_x+.04),3),.12,.36]
    head=dict(center=[LIMB_X,.75,r(3.2+dz)],size=[1.2,1.5,.5])
    z_joined=r(5.35+dz)
    stow=1.20
    carriage=dict(z_joined=z_joined,offsets={"build":.30,"joined":0.0,"stow":stow},speed=.15,tolerance=.002,
                  size=bar,y=-.47,jaw_x=toe_jaw_x,jaw_y=-.26)
    # STOW against the FA-02 toe cap (A03), carriage boxes against the cap's box
    # in world axes; and still clear of the roll head's ring.
    cap_lo,cap_hi=fs.bounds_source("FA-400__001")
    bar_z1=z_joined-stow+bar[2]/2
    bar_top=axis_y-.47+bar[1]/2-SOLE_Y  # bar top above the sole datum
    gap_z=sole_z+cap_lo[2]-bar_z1
    gap_y=max(0.0,cap_lo[1]-bar_top)
    assert math.hypot(gap_z,gap_y)>=STOW_CLEARANCE, ("STOW too close to the toe cap", gap_z, gap_y)
    assert z_joined-stow-bar[2]/2>head["center"][2]+.3+.05+.25, "STOW runs into the roll head"
    # The ring sits on the pin line when the prop's ring posts reach its
    # underside: the prop height is the posts' top in world y.
    contact,pads,column_top=prop_pads(home[1])
    pin_line=r(home[1]+contact-FOOT_CENTER_Y)
    return dict(home=pose(home),axis=[LIMB_X,axis_y,0],roll_speed=20,roll_tolerance=1.0,
        head=head,
        # Beam and jaw boxes in the roll frame: x across, y from the axis, z world.
        beams=dict(x=beam_x,y=-.47,z=[r(3.45+dz),r(7.9+dz)],size=beam_size,
                   # The hinge stands 0.18 m over the beams' centreline, 0.35 m in from
                   # their root. The west spring strut (ram_x) passes outside the toe
                   # clamp's handle; the east one stays in, clear of the floor in a roll.
                   hinge=[r(axis_y-.29),r(head["center"][2]+.6)],ram_x=[1.10,.94],
                   horn=[r(axis_y-.34),r(axis_y+.57),r(head["center"][2]+.36),r(head["center"][2]+.66)]),
        ring=dict(radius=.47,depth=.24,drive=[.075,r(axis_y+.39),r(axis_y+.54),.156,.54]),
        rear_jaws=dict(x=rear_jaw_x,y=rear_jaw_y,z=rear_jaw_z,size=jaw_size),
        carriage=carriage,
        prop=dict(z=r(7.0+dz),stops={"retracted":0.0,"pin_line":pin_line,"prep":r(pin_line+PROP_PREP)},
                  speed=.5,tolerance=.003,pads=pads,column=PROP_COLUMN,column_top=column_top),
        # The roll sweep (±0.95 m about the centreline) waits for the player to step out.
        sweep=dict(half_width=1.25,z=[r(2.9+dz),r(8.3+dz)],height=2.4),
        panel=[r(LIMB_X+2.3),0,r(5.6+dz)],
        # A walkway each side (layout limits): 0.755 m off the west clamp beam
        # strut's horn, 0.905 m off the cradle rack.
        kit_table=dict(center=[r(LIMB_X-2.43),.4,r(5.5+dz)],size=[1.0,.8,3.2]),
        # Rig-base pit: room for the parked sole support and sole pallet #1
        # (|x| 1.10 for its lug pins, 3.5 m long under the foot), 1.8 m deep.
        pit=dict(x=[r(LIMB_X-1.1),r(LIMB_X+1.1)],z=[r(4.35+dz),r(8.95+dz)],depth=1.8))


CRADLE = "FA-103__001"
CRADLE_RIG_CLEARANCE = .5   # C01 beam over the cheek-top pads
CRADLE_DECK_Y = -1.40       # C01 ride deck under the beam (crane_ride deck_y)


def cradle_points():
    """FA-103-L's crane data in its part frame (sources.json): the two cheek-top
    pads (122 x 142 mm at Z1150, X ±515; author_foot_sources.py CRANE_POINTS)
    and the rack contacts under its four bolted feet."""
    pads=fs.DATA["crane_points"][CRADLE]
    points={name:[round(c,4) for c in pads[name]["local"]] for name in ("cradle_outer","cradle_inner")}
    foot_y=round(fs.bounds_local(CRADLE)[0][1],4)
    feet=[fs.to_frame(CRADLE,fs.seat(washer)) for _,washer in fs.stacks(CRADLE)]
    contacts=sorted([round(f[0],4),foot_y,round(f[2],4)] for f in feet)
    return points,contacts


def cradle_task(data, carrier, park):
    """The foot's only crane trip: FA-103-L from its rack in the Foot Bay onto
    the rails, a short carry beside the kit table. The beam rides 0.50 m over
    the cheek-top pads (0.88 m over the cradle's frame origin, 0.17 m over its
    post tops), centred over them, so the cables drop plumb to the pads, 0.44 m
    clear of the posts. It hangs there at the pickup too (Phase 4: the fixed
    0.80 m source height of routes without a rig clearance put the empty
    spreader on the post tops, and the ride's pickup glide stalled)."""
    from crane_routes import plan, up
    node=fs.position(CRADLE)          # FA-103-L's part frame (source metres)
    home=carrier["source_pose"]["position"]
    receiver=pose([r(home[0]+node[0]),r(home[1]+node[1]-.8),r(home[2]+node[2]+.7)])
    source=pose([CRADLE_PAD[0],.68,CRADLE_PAD[1]])
    points,contacts=cradle_points()
    # A low beam from the posts to the kit table's stretcher (foot_cradle_look.gd
    # `_kit_table`: 0.02 m inside the top's edge): no slot is left between them
    # once the cradle has flown.
    west=r(CRADLE_PAD[0]+contacts[0][0]-.1);table=foot_jig(data)["kit_table"]
    east=r(table["center"][0]-table["size"][0]/2+.02)
    tie=dict(center=[r((west+east)/2),.1,r(CRADLE_PAD[1]+(contacts[0][2]+contacts[1][2])/2)],size=[r(east-west),.2,.16])
    return dict(title="Ankle cradle",load_uid=CRADLE,owner="foot",slot=CRADLE,
        source_support="foot_cradle_pad",support="crane_rigging",receiver_equipment="foot_jig",
        secured=dict(milestone="cradle_secured"),endpoint_ids=["magnet_a","magnet_b"],
        # Flat pads on both cheek tops.
        magnetic_points=points,
        source_pose=source,receiver_pose=receiver,
        **plan(source["position"],receiver["position"],lift=[up(3.8)],approach=[up(3.8),up(.08),[0,0,0]],order="zx"),
        approach=dict(axis=[0,-1,0],distance=.08),
        rack_contacts=contacts,rack_ties=[tie],rig_clearance=CRADLE_RIG_CLEARANCE,
        up_y=6.9,console_position=data["crane"]["console"],overhead_y=23.0,park_position=list(park))


WALKWAY = .75   # the 0.52 m player and margin


def euler_basis(degrees):
    """Godot's Basis.from_euler (YXZ) as rows."""
    x,y,z=[math.radians(a) for a in degrees]
    def mul(a,b):return [[sum(a[i][k]*b[k][j] for k in range(3)) for j in range(3)] for i in range(3)]
    rx=[[1,0,0],[0,math.cos(x),-math.sin(x)],[0,math.sin(x),math.cos(x)]]
    ry=[[math.cos(y),0,math.sin(y)],[0,1,0],[-math.sin(y),0,math.cos(y)]]
    rz=[[math.cos(z),-math.sin(z),0],[math.sin(z),math.cos(z),0],[0,0,1]]
    return mul(mul(ry,rx),rz)


def shapes_box(shapes):
    """Box around a part's authored collision shapes (boxes and cylinders), in its frame."""
    lo,hi=[math.inf]*3,[-math.inf]*3
    for shape in shapes:
        half=[v/2 for v in shape["size"]] if shape["type"]=="box" else [shape["radius"],shape["height"]/2,shape["radius"]]
        basis=euler_basis(shape.get("rotation_degrees",[0,0,0]))
        for corner in [[sx*half[0],sy*half[1],sz*half[2]] for sx in (-1,1) for sy in (-1,1) for sz in (-1,1)]:
            at=[shape["position"][i]+sum(basis[i][k]*corner[k] for k in range(3)) for i in range(3)]
            lo=[min(lo[i],at[i]) for i in range(3)];hi=[max(hi[i],at[i]) for i in range(3)]
    return lo,hi


def rack_part(hip, support):
    """The part a hip heavy-part rack stand holds: an assembly's root or a loose part."""
    held=hip["supports"][support]
    if "assemblies" in held:
        assembly=hip["assemblies"][held["assemblies"][0]]
        return assembly["slots"][assembly["root_slot"]]["accepts"]
    return held["parts"][0]


RIGHT_FOOT_DECK = 3.9   # the right foot's and empty pallet's platform, west of the beam


def right_foot_ride(ride, receiver):
    """The right foot lands on the foot rig, and the empty pallet leaves it,
    with the ride platform (1.6 m square) hanging west of the beam where C01's
    lands, between the cradle rack and the kit table; at the staging area it
    hangs on the clear floor between the arm cassette and the store and rest
    (reorganise 2026-12-22; the benches now stand east of the jig)."""
    ride.update(side=[-1,0,0],offset=RIGHT_FOOT_DECK)
    deck=receiver[0]-RIGHT_FOOT_DECK
    table=LIMB_X-2.35-.5
    assert deck+.8<=table-.2, ("right foot ride platform on the kit table", deck)
    for x in (FOOT_STORES["right_foot"][0], PALLET_REST[0]):
        assert x-RIGHT_FOOT_DECK-.8>=ARM_PARKING_X+1.0+.15, ("right foot ride platform on the arm cassette", x)


def leg_member_rides(rides, tasks, data):
    """Where the leg members' ride platforms hang (crane ride clearance,
    2026-12-22). Seated, each deck stands outside the leg rig's walkways in
    plan, so a walkway at any stop leaves it room; the crane's own final
    approach does not sweep the platform. The spars' decks already stood
    outside the right walkway (side +x, 4.15 m) and the right fork's between
    the walkway leaves beyond its seat (side +z, 3.7 m).
    - The left fork takes the right fork's place: its old deck (3.85 m out,
      14 degrees off +z toward +x) overlapped a right walkway leaf when seated.
    - Both shins hang theirs 5.15 m out along +x turned 33.5 degrees toward
      +z: seated outside the right walkway (0.15 m), and at the pickup in the
      gap the racks leave beyond the forks' short members and between the
      shin and spar members (0.15 m). The left shin's old deck (toward -x,
      +z) stood on the left walkway and the shin cradle, the right shin's on
      the right walkway. A deck further along +z would leave the crane park
      and the boarding spot by the console hanging in the closed upper
      leaves; one toward -z would put the hook's long spreader in them.
    Each is judged in its own stage, the moved ones ridden end to end:
    crane_ride_legs_test (left) and crane_ride_right_leg_test (right)."""
    turn=math.radians(33.5)
    for key in ("shin","right_shin"):
        rides[key].update(side=[r(math.cos(turn)),0,r(math.sin(turn))],offset=5.15)
    rides["fork"].update(side=[0,0,1],offset=3.7)
    # The hook block hangs high enough for the platform's arm to pass over the
    # raised knee ram on the hip side's walkway (F10, 2026-12-26).
    # Swing the deck ten degrees so the long empty spreader starts
    # clear of the closed leaves and their forward davits.
    for key in ("spar","right_spar"):
        rides[key].update(hook_above=1.2,side=[r(math.cos(math.radians(10))),0,r(math.sin(math.radians(10)))])
    galleries=data["rail"]["galleries"]
    for key,ride in rides.items():
        if key not in ("shin","fork","spar","right_shin","right_fork","right_spar"):continue
        seat=tasks[key]["receiver_pose"]["position"]
        side=ride["side"];length=math.hypot(side[0],side[2])
        x=seat[0]+ride["offset"]*side[0]/length-LIMB_X
        # The deck (crane_ride bounds: 1.6 m square, turned with the side)
        # clears the walkways' outer edge, or sits between their leaves.
        reach=.8*(abs(side[0])+abs(side[2]))/length
        assert abs(x)-reach>=galleries["deck"][1]+.1 or abs(x)+reach<=galleries["leaf"], (key, "seated ride deck on a leg rig walkway", x)


def foot_rig_post(data):
    """The foot rig's one control post (rig-redesign/controls.md, round three):
    the lift's buttons and the drive's lever, against the south face of the leg
    rig's portal leg on the side away from the kit table, so it opens no slot
    of its own. From its stand nothing hides the sole support as it rises,
    drives in and stops at the seat, and the cradle's ring is a step away. The
    old console at the kit table's end had the other portal leg in the way.
    `body`: the solid's lo and hi corners on the floor, back to the leg."""
    leg=data["rail"]["tailstock"]
    x,z=r(LIMB_X+1.56),r(leg["z"][1]+.26)
    return dict(post=[x,0,z],stand=[r(x+.04),.05,r(z+.59)],body=[[r(x-.255),r(leg["z"][1]+.02)],[r(x+.185),r(z+.09)]])


def foot_bay_audit(layout, data):
    """The Foot Bay tidy (FA-02 identity switch Phase 4): the bays' floor pads
    never overlap; the cradle rack and both foot panels stand inside the Foot
    Bay, the rack closed up to the kit table and every other gap between them
    closed or a walkway the player fits through; and the C01 ride platform
    finds room at the pickup and the landing. Its deck (crane_ride bounds: 1.6
    m square) hangs `offset` west of the beam, which rides over the cradle's
    two pads. Every ridden deck's clearance in the running game is
    crane_ride_clearance_test's."""
    bays=data["bays"]
    for a in bays:
        for b in bays:
            if a<b:
                (ax0,ax1,az0,az1),(bx0,bx1,bz0,bz1)=bays[a]["bounds"][:4],bays[b]["bounds"][:4]
                assert ax1<=bx0 or bx1<=ax0 or az1<=bz0 or bz1<=az0, ("bay floor pads overlap", a, b)
    x0,x1,z0,z1=FOOT_BAY
    jig=layout["foot_jig"];task=layout["crane"]["tasks"]["foot_cradle"]
    table=[[jig["kit_table"]["center"][i]-jig["kit_table"]["size"][i]/2 for i in (0,2)],
           [jig["kit_table"]["center"][i]+jig["kit_table"]["size"][i]/2 for i in (0,2)]]
    def footprint(at,lo,hi):return [[at[0]+lo[0],at[2]+lo[2]],[at[0]+hi[0],at[2]+hi[2]]]
    def gap(a,b):return max(b[0][0]-a[1][0],a[0][0]-b[1][0],b[0][1]-a[1][1],a[0][1]-b[1][1])
    def inside(a):return x0<=a[0][0] and a[1][0]<=x1 and z0<=a[0][1] and a[1][1]<=z1
    rack=footprint(task["source_pose"]["position"],*fs.bounds_local(CRADLE))
    sweep_x0=LIMB_X-jig["sweep"]["half_width"]
    assert inside(rack) and rack[1][0]<sweep_x0, ("cradle rack", rack)
    # A gap is closed (no one fits in) or a walkway: the 0.52 m player and margin.
    def passable(g):return g<.05 or g>=WALKWAY
    assert .02<=table[0][0]-rack[1][0]<.05, ("cradle rack against the kit table", rack, table)
    panels={}
    for name,panel,base in [("FOOT JIG",jig["panel"],[[.03,-.95],[.17,.95]])]:
        panels[name]=[[panel[0]+base[0][0],panel[2]+base[0][1]],[panel[0]+base[1][0],panel[2]+base[1][1]]]
        assert inside(panels[name]) and passable(gap(panels[name],table)) and gap(panels[name],rack)>=WALKWAY, (name, panels[name])
    # The foot rig's post closes up to the portal leg behind it, clear of
    # the way the rig and its pallet drive through the portal.
    post=layout["foot_carrier"]["controls"]["body"];leg=data["rail"]["tailstock"]
    portal=[[LIMB_X+leg["legs"][0],leg["z"][0]],[LIMB_X+leg["legs"][1],leg["z"][1]]]
    lane=LIMB_X+max(layout["foot_carrier"]["bogie"][0]/2,data["rail"]["pallet"]["lugs"]["x"][1])
    assert gap(post,portal)<.05 and post[0][0]>=lane+.2, ("foot rig post", post, portal, lane)
    ride=layout["crane"]["ride"]["routes"]["foot_cradle"]
    assert ride["side"]==[-1,0,0]
    # The deck rests above the floor (crane_ride.DECK_REST) with the magnets on.
    pads=list(cradle_points()[0].values())
    centre=[sum(p[i] for p in pads)/len(pads) for i in range(3)]
    pickup_beam=task["source_pose"]["position"][1]+centre[1]+task["rig_clearance"]
    assert pickup_beam+ride["deck_y"]>=.035, ("C01 deck under the floor at the pickup", ride["deck_y"])
    def deck(frame):
        x,z=frame[0]+centre[0]-ride["offset"],frame[2]+centre[2]
        return [[x-.8,z-.8],[x+.8,z+.8]]
    landing=deck(task["receiver_pose"]["position"])
    assert gap(landing,rack)>=.5 and gap(landing,table)>=.15, ("C01 landing deck", landing)
    # At the pickup the deck stands clear of the hip's heavy-part rack: its
    # stands and the loads waiting on them (the lean cradle reaches 0.98 m
    # out), whichever the player crane first.
    hip=json.loads((ASSETS/"hip-workshop.json").read_text())
    pickup=deck(task["source_pose"]["position"])
    for rid,stand in hip["equipment"]["rack"].items():
        at,size=stand["position"],stand["stand_size"]
        assert gap(pickup,[[at[0]-size[0]/2,at[2]-size[1]/2],[at[0]+size[0]/2,at[2]+size[1]/2]])>=.5, ("C01 pickup deck", rid)
        lo,hi=shapes_box(hip["parts"][rack_part(hip,rid)]["collision_shapes"])
        assert gap(pickup,footprint(at,lo,hi))>=.25, ("C01 pickup deck by the load on", rid)


def hip_tasks(layout, data, park):
    """The frame-up hip's five rig trips (hip-build-design.md, crane trips):
    the sockets from their turnover stands, the bearing, yoke and cradle from
    the heavy-part rack. Places come from the hip rig's equipment spec, which
    author_hip_build.py writes into hip-workshop.json."""
    from crane_routes import plan, up
    hip = json.loads((ASSETS / "hip-workshop.json").read_text())["equipment"]
    bulky = data["bulky_fixture"]["templates"]["pelvis"]["position"]
    def at(offset):return [r(bulky[i]+offset[i]) for i in range(3)]
    common = dict(support="crane_rigging", source_equipment="hip_rig", receiver_equipment="hip_rig",
                  receiver_place="bulky_fixture", endpoint_ids=["magnet_a","magnet_b"], approach=dict(axis=[0,-1,0],distance=.12),
                  rig_clearance=1.4, up_y=8.0, rack_contacts=[], console_position=data["crane"]["console"],
                  overhead_y=23., park_position=list(park))
    trips = [
        ("socket_l","Left hip socket","assembly","socket_l","pelvis","socket_l","socket_stand_l",hip["stands"]["socket_stand_l"]["center"],at([-1.1,0,0]),"socket_l_secured",
         {"socket_front":[0,.62,-.35],"socket_rear":[0,.62,.45]}),
        ("socket_r","Right hip socket","assembly","socket_r","pelvis","socket_r","socket_stand_r",hip["stands"]["socket_stand_r"]["center"],at([1.1,0,0]),"socket_r_secured",
         {"socket_front":[0,.62,-.35],"socket_rear":[0,.62,.45]}),
        ("hip_bearing","Waist bearing","part","PV-300__001","pelvis","bearing","heavy_rack_bearing",hip["rack"]["heavy_rack_bearing"]["position"],at([0,1.30,0]),"bearing_secured",
         {"bearing_left":[-.55,.135,0],"bearing_right":[.55,.135,0]}),
        ("hip_yaw","Lean yoke","assembly","yaw","pelvis","yaw","heavy_rack_yoke",hip["rack"]["heavy_rack_yoke"]["position"],at([0,1.39,0]),"yaw_seated",
         {"yoke_left":[-.78,.50,0],"yoke_right":[.78,.50,0]}),
        ("hip_lean","Lean cradle","assembly","lean","yaw","cradle","heavy_rack_cradle",hip["rack"]["heavy_rack_cradle"]["position"],at([0,1.70,0]),"cradle_seated",
         {"cradle_left":[-.84,.435,0],"cradle_right":[.84,.435,0]}),
    ]
    tasks = layout["crane"]["tasks"]
    for key,title,payload,load,owner,slot,source,source_at,receiver_at,secured,points in trips:
        # A socket hangs in front of the crossbeam: it lowers 0.7 m forward of
        # its seat, then slides back with its tongue into the crossbeam pocket.
        front = -.7 if key.startswith("socket") else 0
        approach = ([[0,r(5.2-receiver_at[1]),front],[0,0,front],[0,0,0]] if front else
                    [up(r(5.2-receiver_at[1])),up(.12),[0,0,0]])
        task = dict(common,title=title,payload=payload,load_uid=load,owner=owner,slot=slot,source_support=source,
                    secured=dict(milestone=secured),magnetic_points=points,
                    spreader_points=[[p[0],0,p[2]] for p in points.values()],
                    source_pose=pose(source_at),receiver_pose=pose(receiver_at),
                    **plan(source_at,receiver_at,lift=[up(r(5.2-source_at[1]))],approach=approach,order="xz"))
        if front:task["approach"] = dict(axis=[0,0,1],distance=-front)
        if owner != "pelvis":task["mate_top_level"] = True
        tasks[key] = task
    # Every ridden route (crane ride clearance, 2026-12-22: each ridden end to
    # end in its own stage, crane_ride_hip_frame_test and _hip_waist_test):
    # - From the heavy-part rack the platform hangs behind the load, as on the
    #   hip delivery, 2.6 m back: at the rack its deck (z 6.2-7.8) stands
    #   between the loads and the socket stands' bases (0.5 m), and behind the
    #   hip at the seat. At 3.3 m it hung over the stands, and the bearing's
    #   descent stalled at deck height 1.16 m.
    # - A socket's hangs in front of it, 2.15 m out, turned 10 degrees in toward
    #   the hip's centreline: at the stand between the rack's loads and the
    #   socket (0.4 m), at the seat in front of the hip, where the rider watches
    #   the socket slide back into its pocket. It boards at the
    #   console spot the store trips use, 1.16 m nearer the park than the
    #   other rig trips' spot, so the hook, which hangs behind the deck, keeps
    #   the socket spreader out of the closed upper leaves.
    ride = layout["crane"]["ride"]["routes"]
    turn = math.radians(10)
    for key,*_ in trips:
        # Boarding x 1.0 from the park point: the widest rig (the hip's, 2.98 m)
        # hangs clear of the left leg gallery's outer edge (x 11.1 at the station).
        place = dict(side=[0,0,1],offset=2.6,boarding_offset=[1.0,.035,2.72])
        if key.startswith("socket"):
            inward = 1 if key == "socket_l" else -1
            place = dict(side=[r(inward*math.sin(turn)),0,r(-math.cos(turn))],offset=2.15,boarding_offset=[.02,.035,2.1])
        ride[key] = dict(side=place["side"],offset=place["offset"],deck_y=-1.72,boarding_offset=place["boarding_offset"],
                         pickup_capture=dict(radius=.85,height=1.1),landing_capture=dict(radius=.65,height=.85))
    places = layout["crane"]["places"]
    places["socket_stands"] = dict(title="Socket stands",supports=["socket_stand_l","socket_stand_r"])
    places["heavy_part_rack"] = dict(title="Heavy-part rack",supports=["heavy_rack_bearing","heavy_rack_yoke","heavy_rack_cradle"])
    # The hip, its rig trips and the first leg go in any order (user decision).
    order = layout["crane"]["order"]
    group = [step for step in order if isinstance(step,list)][0]
    for key in reversed([t[0] for t in trips]):
        if key not in group:group.insert(0,key)


# The thigh plate stands' floor frame: under the plates' lowest edge (author_leg_armour.py FOOT).
FRAME = dict(height=.12, width=.12)
# Where the front plate's rail, along the wall, meets the hall's wall column (hangar_shell.gd HangarSteel, x 25.25 to
# 25.85, z from 9.65): near the wall, clear of the parked leg rig's corner.
WALL_COLUMN = (25.6, 9.65)


# A part lying as it does on the leg rolled rear up (indexed_leg_rail.gd frame).
REAR_UP = [-90,180,0]


def armour_tasks(layout, data, park):
    """The leg's crane plates (author_leg_armour.py `cranes`), from their stands
    in the module stores. The first goes on the leg lying at the rig: down
    beside it, then level onto its stay. The `docked` ones go on the leg hanging
    at the gantry: over the open upper front, down beside the leg, and in.
    Returns those last ones' landing lamps, from the seat."""
    lamps = {}
    from crane_routes import plan, up
    group = [step for step in layout["crane"]["order"] if isinstance(step,list)][0]
    after = "spar"
    armour = json.loads((ASSETS / "leg-armour.json").read_text())
    for spec in armour["cranes"]:
        key, source = spec["task"], spec["position"]
        task = dict(support="crane_rigging", source_support=spec["support"], load_uid=spec["load_uid"], owner=spec["owner"], slot=spec["slot"], title=spec["title"],
            secured=dict(milestone=spec["milestone"]), console_position=data["crane"]["console"], park_position=list(park), overhead_y=23.0,
            endpoint_ids=["magnet_a","magnet_b"], magnetic_points=spec["points"], rack_contacts=spec["contacts"], receiver_equipment="leg_rail")
        ride = dict(side=[0,0,1],offset=3.7,deck_y=-1.72,boarding_offset=[1.0,.035,2.72],
            pickup_capture=dict(radius=.6,height=1.1),landing_capture=dict(radius=.4,height=.85))
        x, y, z = spec["seat"]
        if spec.get("docked"):
            hip, robot = data["robot"]["hips"][0], data["robot"]["origin"]
            seat = [r(hip+x), r(robot[1]+y), r(robot[2]+z)]
            # High enough to cross the hip and the gantry with the load hanging.
            travel = r(seat[1]+DOCKED_TRAVEL)
            task.update(up_y=r(travel+3.0), magnetic_normal=spec["normal"], spreader_points=spec["spreader"], rig_center_offset=spec["rig"], rig_clearance=spec["clearance"],
                sweep_rig=True, mate_top_level=True, sign=False, source_pose=pose(source), receiver_pose=pose(seat),
                approach=dict(axis=[r(-c) for c in _unit(spec["out"][-1])],distance=max(abs(c) for c in spec["out"][-1])),
                **plan(source,seat,lift=[up(r(travel-source[1]))],approach=[*spec["out"],[0,0,0]],order="lane",lane_z=TRANSFER_LANE["z"]))
            if "fronts" in spec:task["needs_front"] = spec["fronts"]
            ride.update(side=spec["side"],offset=spec["offset"],deck_y=spec["deck_y"])
            lamps[key] = spec["lamps"]
        elif spec.get("leg_pose") == "rear_up":
            # The seat in the leg raised and rolled rear up: leg x, y, z -> world -x, z, y,
            # as it lies on its stand. Straight down onto the leg from the crossing.
            seat = [r(LIMB_X-x), r(data["rail"]["roll_axis_y"]+z), r(data["rail"]["home_z"]-5.1+y)]
            task.update(up_y=6.88, source_pose=pose(source,REAR_UP), receiver_pose=pose(seat,REAR_UP), approach=dict(axis=[0,-1,0],distance=.5),
                leg_pose=spec["leg_pose"], sign=False, rig_clearance=spec["clearance"], rack_base=_on_shelving(layout["workshop"]["parts_hall"],spec),
                **plan(source,seat,lift=[up(r(spec["travel"]-source[1]))],approach=[[0,r(spec["travel"]-seat[1]),0],[0,.5,0],[0,0,0]]))
            ride.update(side=spec["side"],offset=spec["offset"])
        else:
            # The seat in the leg lying front up at the rig: leg x, y, z -> world x, z, -y.
            # The platform hangs beyond the hip end of the leg, clear of its walkways.
            seat = [r(LIMB_X+x), r(LYING_Y-z), r(data["rail"]["home_z"]-5.1+y)]
            # Off the shelving the way in crosses the foot clamp's portal (6.4 m tall):
            # the platform, below the load, passes over it. `up_y` is where the crane
            # parks: any higher and its platform hangs in the lower gantry's swing.
            travel, out = 7.1 if "on" in spec else 6.2, spec["approach_out"]
            task.update(up_y=6.88, source_pose=pose(source,[90,0,0]), receiver_pose=pose(seat,[90,0,0]), approach=dict(axis=[-1 if out > 0 else 1,0,0],distance=abs(out)),
                **plan(source,seat,lift=[up(r(travel-source[1]))],approach=[[out,r(travel-seat[1]),0],[out,0,0],[0,0,0]]))
            if "side" in spec:
                task.update(sign=False,rig_clearance=spec["clearance"])
                ride.update(side=spec["side"],offset=spec["offset"])
            if "clamps" in spec:task["leg_clamps"] = spec["clamps"]
            if "on" in spec:task["rack_base"] = _on_shelving(layout["workshop"]["parts_hall"],spec)
        layout["crane"]["tasks"][key] = task
        layout["crane"]["ride"]["routes"][key] = ride
        layout["crane"]["places"][spec["support"]] = dict(title=spec["place"],supports=[spec["support"]])
        if key in group:group.remove(key)
        group.insert(group.index(after)+1,key)
        after = key
    _plate_stand_frame(layout["crane"]["tasks"])
    _leg_stock_frame(layout["crane"]["tasks"])
    return lamps


def chest_base_tasks(layout, data, park):
    """The chest base's and skeleton's crane loads (author_chest_build.py `cranes`), from their rack
    straight down onto the chest lift, up for the base's own and down for the skeleton's."""
    from crane_routes import plan, up
    build = json.loads((ASSETS / "chest" / "chest-build.json").read_text())
    order = layout["crane"]["order"]
    for spec in build["cranes"]:
        if spec.get("receiver") == "armour_drive":
            number = spec["load_uid"].split("__")[0]
            place = next(p for p in data["chest_racks"]["places"] if p["number"] == number)
            place.setdefault("trips", []).append(spec["task"])
        key, source, seat = spec["task"], spec["position"], spec["seat"]
        assembly, straight = spec["load_uid"] == spec["owner"], spec.get("straight", .5)
        lift, turned = [up(r(5.0-source[1]))], {}
        if key == "pilot_door" or spec.get("roll_up"):
            lift.insert(0, up(1.4))
            turned = dict(rotations=dict(source=spec["rotation"], lift=[spec["rotation"], spec["seat_rotation"]], carry=spec["seat_rotation"]))
        if "sling" in spec:  # It rolls upright in its straps, clear of the stands it left.
            lift.insert(0, up(.9))
            turned = dict(rotations=dict(source=spec["rotation"], lift=[spec["rotation"], spec["seat_rotation"]], carry=spec["seat_rotation"]))
        if "rolled" in spec:  # Over about its own length first, on the way up; the crane turns it level later.
            lift.insert(1, up(1.8))
            turned["rotations"]["lift"] = [spec["rotation"], spec["rolled"], spec["rolled"]]
        layout["crane"]["tasks"][key] = dict(title=spec["title"],payload="assembly" if assembly else "part",load_uid=spec["load_uid"],owner=spec["owner"],slot=spec["slot"],
            source_support=spec["support"],support="crane_rigging",receiver_equipment=spec.get("receiver","chest_lift"),**(dict(receiver_support=spec.get("receiver_support","chest_lift_bed")) if assembly else {}),
            secured=dict(milestone=spec["secured"]),endpoint_ids=["magnet_a","magnet_b","magnet_c","magnet_d"][:len(spec["points"])],magnetic_points=spec["points"],rack_contacts=[],sign=False,
            console_position=data["crane"]["console"],park_position=list(park),overhead_y=23.0,rig_clearance=1.5,up_y=6.9,
            source_pose=pose(source,spec["rotation"]),receiver_pose=pose(seat,spec["seat_rotation"]),approach=dict(axis=[0,-1,0],distance=straight),
            **plan(source,seat,lift=lift,approach=[[0,r(5.0-seat[1]),0],[0,straight,0],[0,0,0]],**turned))
        # The shelves are already fitted. Enter behind them with the posts,
        # from the open inner edge with each web, and in front with the brow.
        # Keep the broad folded brow entirely outside the frame on descent.
        if key.startswith(("panel_ch_903_", "panel_ch_905_", "panel_ch_917_")):
            task = layout["crane"]["tasks"][key]
            if key.startswith("panel_ch_903_"):
                entry = [0, 0, .4]
            elif key.startswith("panel_ch_905_"):
                entry = [-.4 if key.endswith("_001") else .4, 0, 0]
            else:
                entry = [0, .05, -1.2]
            distance = math.hypot(*entry)
            task["approach"] = dict(axis=[r(-v/distance) for v in entry], distance=r(distance))
            task.update(plan(source,seat,lift=lift,approach=[[entry[0],r(5.0-seat[1]),entry[2]],entry,[0,0,0]]))
        if "armour_entry" in spec:
            task = layout["crane"]["tasks"][key]
            if "mate_within" in spec:task["mate_within"] = spec["mate_within"]
            approach = spec["armour_entry"]
            if spec["rotation"] != spec["seat_rotation"] and "sling" not in spec:
                lift.insert(0, up(1.5))
                turned = dict(rotations=dict(source=spec["rotation"], lift=[spec["rotation"],spec["seat_rotation"]], carry=spec["seat_rotation"]))
            lead = list(approach[0])
            lead[1] = r(5.0-seat[1])
            task.update(plan(source, seat, lift=lift, approach=([lead]+approach if len(approach)==2 else approach), **turned))
            if spec.get("station"):task.update(source_station=True, follow_owner="chest_base")
        if key == "pilot_door":layout["crane"]["tasks"][key]["source_station"] = True
        if "fork" in spec:
            # The last two legs enter under the cockpit floor and lower the
            # cradle into the shoes. The ring travels level onto its rods.
            drop = spec["drop"]
            behind = r(12.10-seat[2])
            approach = [[0,drop,behind],[0,drop,0] if drop else [0,0,.18],[0,0,0]]
            task = layout["crane"]["tasks"][key]
            if spec.get("station"):
                # Lift clear before rolling the plate from the pad to hanging attitude.
                behind = .6
                approach = [[0,drop,behind],[0,drop,0],[0,0,0]]
                lift.insert(0, up(.85))
                turned = dict(rotations=dict(source=spec["rotation"], lift=[spec["rotation"], spec["seat_rotation"]], carry=spec["seat_rotation"]))
                task["source_station"] = True
            task.update(plan(source,seat,lift=lift,approach=approach,**turned))
            task.update(dock_fork=spec["fork"], rig_adapter="chest_lift",
                        rig_center_offset=[0,0,spec["fork"]], spreader_points=[[x,0,0] for x,_,z in spec["points"].values()])
            task["approach"] = dict(axis=[0,-1,0] if drop else [0,0,-1],distance=drop or .18)
        if spec.get("hand"):
            layout["crane"]["tasks"][key]["hand"] = spec["hand"]
        if spec.get("trial"):
            task = layout["crane"]["tasks"][key]
            task["trial"] = spec["trial"]
            if spec["trial"] != "hook_ball":
                # Slide the open side round the captive handle before seating.
                clearance = .59 if spec.get("hand") else .57
                dz = -clearance if spec["trial"] == "lower_first" else clearance
                task.update(**plan(source, seat, lift=lift, approach=[
                    [0,r(5.0-seat[1]),dz],[0,.012,dz],[0,0,0]]))
        if spec.get("tie"):
            lift.insert(0,up(1.6))
            turns = dict(source=spec["rotation"], lift=[spec["rotation"],[0,0,0]],carry=[0,0,0])
            task = layout["crane"]["tasks"][key]
            task.update(approach=dict(axis=[0,0,1],distance=.6),
                        **plan(source,seat,lift=lift,rotations=turns,approach=[[0,r(5-seat[1]),-.6],[0,0,-.6],[0,0,0]]))
        if "entry" in spec:
            # Lift off the spindle before turning the tongue towards the beam.
            dx = spec["entry"]*straight
            lift.insert(0, up(1.55))
            turns = dict(source=spec["rotation"], lift=[spec["rotation"], [0,0,0]], carry=[0,0,0])
            task = layout["crane"]["tasks"][key]
            task.update(approach=dict(axis=[-spec["entry"],0,0],distance=straight),
                        **plan(source,seat,lift=lift,rotations=turns,approach=[[dx,3,0],[dx,0,0],[0,0,0]]))
        if spec.get("side_entry"):
            task = layout["crane"]["tasks"][key]
            axis = -1 if spec.get("hand") else 1
            task.update(approach=dict(axis=[axis,0,0], distance=straight),
                        **plan(source, seat, lift=lift, approach=[[-axis*straight,r(5.0-seat[1]),0],[-axis*straight,0,0],[0,0,0]]))
        if spec.get("payload") == "assembly":layout["crane"]["tasks"][key]["payload"] = "assembly"
        if "source" in spec:layout["crane"]["tasks"][key]["source_equipment"] = spec["source"]
        # The beam comes down between the plates of both forks: it touches them all along its straight way.
        if "sling" in spec:layout["crane"]["tasks"][key].update(level_contact=dict(lift=0,seat=straight,rests=[]),rig_adapter=spec["source"],handle_points=spec["handles"],spreader_points=[[at[0],0,0] for at in spec["points"].values()])
        # The rider hangs over the free floor north-east of the rack, a low step up, and before
        # the lift's corner, the open side clear of the pendant's post. The second beam lies
        # deeper in the rack: its platform hangs farther round, clear of the rack beside it.
        # `wait`: where it hangs for the rider, its spreader clear of the teleporter's pad.
        turn, offset, wait = {"side_beam_1":(35,2.6,[-.15,.035,2.0]),"side_beam_2":(45,2.9,[.02,.035,2.1]),
                              "cross_beam_1":(55,3.3,[.02,.035,2.1]),"cross_beam_2":(50,2.9,[.02,.035,2.1]),"front_floor":(80,2.3,[.02,.035,2.1])}.get(
                                  # The spine's hangs over the walkway south of row A, between the crane's column and the backpack's stand.
                                  key,(180-math.degrees(math.asin(max(-1,(-10.3-source[0])/2.6))),2.6,[-.15,.035,2.0]))
        # The rider of the header and of the spine foot hangs south of row A, past the backpack's stand, and
        # behind the lowered chest: (east, south) of the load. The first front rib's hangs before the chest, and at the rack
        # between the side beams' end and the rib. The top bands' hangs east of them, clear of the stairs and the knee fork.
        beside = {"pilot_door":(-2.2,0),"hatch_over":(0,2.7),"socket_half_1":(2.6,0),"socket_half_2":(2.6,0),"socket_ball":(2.6,0),"socket_rim":(-1.3,-2.0),"socket_saddle":(2.6,0),"socket_crown":(0,-2.6),"header_1":(2.15,2.7),"header_2":(.73,2.7),"spine_foot":(1.55,2.27),"front_rib_1":(-.4,-2.45),
                  "band_rack_r":(2.8,.8),"band_rack_l":(2.8,.8),"band_r":(2.4,-1.6),"band_l":(2.4,-1.6),
                  # South of the trestles. The spoke rider hangs north of A between B and C1.
                  "top_plate":(1.9,2.3),"neck_nest":(0,2.7),"neck_foot":(0,2.3),"neck_on":(0,2.7),"neck_flange":(1.9,2.3),"neck_spoke":(.5,-2.7)}.get(key)
        if "fork" in spec:beside = (1.95,1.45) if key=="hang_ring" else (0,2.5)
        if key.startswith("panel_"):beside = (0,-2.55)
        if spec.get("hand"):
            # The left rider must pass north of the neck trestles on both
            # trips between the stock, the lining timbers and the rim.
            beside = (-2.45,-2.45) if "socket_half_" in spec["load_uid"] else (-2.6,0)
        if spec.get("trial") and not spec.get("hand"):beside = (2.6,0)
        # Keep the deck east of the pads and north of the neck trestles.
        if spec.get("station"):beside = (1.95,1.45)
        if spec.get("tie"):beside = (0,-2.6)
        if spec.get("roll_up"):beside = (0,2.65)
        if "entry" in spec:beside = (2.6,0) if spec["entry"]>0 else (0,-2.6)
        if "armour_entry" in spec:beside = (0,-2.65)
        if beside:turn, offset = math.degrees(math.atan2(beside[0],-beside[1])), r(math.hypot(*beside))
        # Where that place is taken when the load goes: one the platform check found clear (stage_fixtures.gd, FIND_SIDES).
        turn, offset = RIDER_SIDES.get(key, (turn, offset))
        # Its rider north of the hook, the spoke's spreader hangs south of them: clear of the pad from .2 east,
        # of the closed upper gantry up to 2.15 south, and beside the teleporter from 2.1.
        if key == "neck_spoke":wait = [.27,.035,2.14]
        if key in ("mount_chest_top", "header_1"):wait = [0,.035,2.30]
        side = [r(math.sin(math.radians(turn))),0,r(-math.cos(math.radians(turn)))]
        # Lifted below its middle, a load brings the hook and the platform lower: the deck and its hanger stay off the floor.
        # A beam that lies on its front has its y level, its z up.
        lowest = min(at[2 if spec["rotation"][0] else 1] * (-1 if spec["rotation"][2] else 1) for at in spec["points"].values())
        if "socket_half_" in spec["load_uid"]:lowest = .09
        low = lowest-.05 if lowest < 0 else min(.05,lowest+.03)
        if "sling" in spec:low = spec["sling"]-1.5  # its bar and straps, under the hook's own clearance
        # Keep the original drop for the raised rack pickups. The foot turns
        # in straps over fixed trestles, so shorten its drop by 50 mm instead.
        rise = chest_racks.NECK_RISE.get(spec["load_uid"].split("__")[0], .05 if key == "neck_foot" else 0)
        # The hatch lands lower than it starts. Leave the same extra 50 mm
        # under its hanger at the lower stop as for the neck foot.
        # The header posts extend below the deck on these three low stands.
        # Keep at least 20 mm of air beneath them as the load rises.
        if key in ("hang_ring", "mount_hatch_frame", "mount_belly_panel"):rise = .10
        if key == "hatch_over":rise = .05 + max(0, source[1]-seat[1])
        layout["crane"]["ride"]["routes"][key] = dict(side=side,offset=offset,deck_y=r(.07+rise-source[1]-low-1.5),boarding_offset=wait,
            pickup_capture=dict(radius=.6,height=1.1),landing_capture=dict(radius=.4,height=r(straight+.35)))
        if spec.get("tie") or spec.get("roll_up") or "rolled" in spec or "entry" in spec or spec.get("station"):layout["crane"]["ride"]["routes"][key]["lift_through"] = 2
        if spec.get("held"):layout["crane"]["ride"]["routes"][key]["seat_holds"] = False  # the crane holds it until it is fastened
        if "clear" in spec:  # Its deck on the floor there: the rider steps off.
            route = layout["crane"]["ride"]["routes"][key]
            route["clear"] = [spec["clear"][0],r(.035-route["deck_y"]),spec["clear"][1]]
        if key in order:order.remove(key)
        order.insert(order.index("core"),key)
    layout["crane"]["aside"] = [spec["task"] for spec in build["cranes"]]  # service_crane.gd _passes_aside
    layout["crane"]["places"]["chest_beam_rack"] = dict(title="Chest rack",supports=[spec["support"] for spec in build["cranes"]])
    layout["crane"]["places"]["chest_lift"] = dict(title="Chest lift",supports=["chest_lift_bed",build["parents"][0]["id"]])
    layout["crane"]["places"]["chest_trestles"] = dict(title="Trestles",supports=[parent["location"].removeprefix("support:") for parent in build["parents"] if parent["id"] in chest_neck.PAGES])


def _plate_stand_frame(tasks):
    """The thigh plates' posts stand on one low floor frame, so the four are one
    stand: a rail under the hanging leg's plates and a cross rail to the inner
    plate's nearest post. The front plate's two have a rail of their own,
    tied to the wall column beside it."""
    posts = lambda key: [[tasks[key]["source_pose"]["position"][k]+at[k] for k in (0,2)] for at in tasks[key]["rack_contacts"]]
    upright = [p for key in ("outer_cheek","rear_inner_plate","rear_outer_plate") for p in posts(key)]
    # The inner plate lies turned, its leg y along the hall's z.
    lying = tasks["inner_cheek"]; at = lying["source_pose"]["position"]
    inner = [[at[0]+c[0], at[2]+c[1]] for c in lying["rack_contacts"]]
    x = tasks["outer_cheek"]["source_pose"]["position"][0]+tasks["outer_cheek"]["rack_contacts"][0][0]
    front, back = min(p[1] for p in upright), max(p[1] for p in upright)
    near = min(inner, key=lambda p: abs(p[1]-front))
    y, w = FRAME["height"], FRAME["width"]
    tasks["outer_cheek"]["rack_ties"] = [
        dict(center=[r(x), r(y/2), r((front+back)/2)], size=[w, y, r(back-front)]),
        dict(center=[r((x+near[0])/2), r(y/2), r((near[1]+front)/2)], size=[r(x-near[0]), y, w])]
    x0, z = min(posts("front_plate"))
    west, front = WALL_COLUMN
    tasks["front_plate"]["rack_ties"] = [
        dict(center=[r((x0-w/2+west+w)/2), r(y/2), r(z)], size=[r(west+w-x0+w/2), y, w]),
        dict(center=[r(west+w/2), r(y/2), r((z+w/2+front)/2)], size=[w, y, r(front-z-w/2)])]


# The leg stock's row: each stand's stretch of the shared floor beam (x), end to end.
LEG_STOCK_ROW = dict(shin=(-11.30, -9.75), right_shin=(-9.75, -8.10), fork=(-8.10, -6.375), right_fork=(-6.375, -4.60), spar=(-4.60, -3.55), right_spar=(-3.55, -2.55))
LEG_STOCK_BEAM_Z = 19.50


def _leg_stock_frame(tasks):
    """The six leg members' posts stand on one low floor frame, so they are one row:
    a foot under each stand's posts along the leg, and its stretch of the beam across
    them all. The left shin stands furthest out and has a second beam under its
    front brackets. A stand sinks with its own foot and beam (empty_stands.gd)."""
    y, w = FRAME["height"], .16
    for key, (x0, x1) in LEG_STOCK_ROW.items():
        task = tasks[key]
        at, half = task["source_pose"]["position"], task.get("rack_post", .22)/2
        posts = [(at[0]+c[0], at[2]+c[1]) for c in task["rack_contacts"]]
        front, back = min(p[1] for p in posts), max(p[1] for p in posts)
        across = [LEG_STOCK_BEAM_Z]+([front-.27] if key == "shin" else [])
        z0, z1 = min([front-half]+[z-w/2 for z in across]), max(back+half, LEG_STOCK_BEAM_Z+w/2)
        feet = sorted({r(p[0]) for p in posts}) if back-front < .1 else [r(at[0])]
        assert all(x0 <= x-w/2 and x+w/2 <= x1 for x in feet) and z0 < LEG_STOCK_BEAM_Z < z1, (key, "off the leg stock's row")
        task["rack_ties"] = [dict(center=[r((x0+x1)/2), r(y/2), r(z)], size=[r(x1-x0), y, w]) for z in across]
        task["rack_ties"] += [dict(center=[x, r(y/2), r((z0+z1)/2)], size=[w, r(y-.004), r(z1-z0)]) for x in feet]


def _on_shelving(hall, spec):
    """The top a crane load's posts stand on: they and the load stay over its own
    shelving unit, clear of the aisles beside it."""
    unit = next(u for u in hall["units"] if u["id"] == spec["on"])
    x, y, z = spec["position"]
    for cx, cy, cz in spec["contacts"]:  # lying: the leg's y runs along the hall's z, its z down, or up when rear up
        if spec.get("leg_pose") == "rear_up":cx, cz = -cx, -cz
        assert unit["x0"]+.1 <= x+cx <= unit["x1"]-.1 and unit["z0"]+.1 <= z+cy <= unit["z1"]-.1 and y-cz > hall["height"], (spec["task"], "post off the shelving")
    return hall["height"]


def _unit(v):
    length = math.sqrt(sum(c*c for c in v))
    return [r(c/length) for c in v]


def delivery_inputs(layout, data):
    """Project shared workshop coordinates into supported equipment routes."""
    from copy import deepcopy
    from crane_routes import plan, up, at
    # The layout doubles as input for ride offsets, places and order.
    # Retire both legs of each old store → rig → neck trip on regeneration.
    crane = layout["crane"]
    for load in ("head_baseplate", "head_left", "head_right", "head_top", "head_crown"):
        for key in (load, load+"_to_fixture"):
            crane["tasks"].pop(key, None)
            crane["ride"]["routes"].pop(key, None)
            if key in crane["order"]:crane["order"].remove(key)
        crane["places"].pop(load+"_store", None)
        final = crane["places"]["final_bay"]["supports"]
        if load+"_receiver" in final:final.remove(load+"_receiver")
    bulky=data["bulky_fixture"]["templates"]
    robot=data["robot"]
    park=[data["crane"]["park"][0],0,data["crane"]["park"][2]]
    def position(record):return record["position"]
    layout["parent_homes"]["pelvis"]=position(bulky["pelvis"])
    carrier=layout["foot_carrier"]
    # FA-01's scene origin is (0,.8,-.7) relative to its sole datum.
    # The receiver is the leg rig's lying root (LYING_Y) with that offset.
    home_z=r(6.3+FOOT_DZ)
    carrier.update(source_pose=pose([LIMB_X,r(SOLE_Y+.8),home_z]), receiver_pose=pose([LIMB_X,r(LYING_Y+.7),10.2],[90,0,0]),
                   route=[pose([LIMB_X,r(SOLE_Y+.8),home_z]),pose([LIMB_X,r(LYING_Y+.8),home_z]),pose([LIMB_X,r(LYING_Y+.8),8.7]),pose([LIMB_X,r(LYING_Y+.7),10.2],[90,0,0])],
                   # Seconds of the lift to TRAVEL, the level 4.1 m run to the
                   # portal and the cradle's 90 degree tip, stop to stop.
                   durations=[6,3,4.5],controls=foot_rig_post(data),contacts=[[-.43,-.8,1.13],[.43,-.8,1.13]],
                   # The bogie's chassis (width, height, length): the carrier's swept solid and
                   # the drawn bogie's envelope (foot_rig_look.gd); the sole crossbar's solid
                   # is as wide. 1.30 wide (rig redesign).
                   sole_pad_size=[.18,.07,.66], bogie=[1.3,.28,1.4], assembly="foot",receiver_owner="left_leg",receiver_slot="foot",
                   assignments={"foot":"left_leg","right_foot":"right_leg"},
                   sole_route=data["foot_dispatch"]["sole_route"],root_offset=[0,.8,-.7])
    # The located end stops bear on the FA-02 heel's end (foot Y -850; FA-01's
    # was -760), each on whatever ends furthest back in its own x band and
    # height (clipped meshes): there the heel pads' flat rear faces, one quad
    # each from X 117 to 603, so their vertices lie outside the band.
    stop=[.18,.14,.04]
    def heel_in(x):
        fits=[fs.fitted_box(u,[x-stop[0]/2,0,-3],[x+stop[0]/2,stop[1],3],source=True) for u in SOLE_PARTS]
        return max(fit[1][2] for fit in fits if fit)
    carrier["end_stop"]=dict(centers=[[x,-.73,r(heel_in(x)+stop[2]/2+.7)] for x in (-.43,.43)],size=stop)
    for x,_,z in carrier["contacts"]:   # each heel contact falls under an FA-02 heel pad
        assert any(lo[0]<=x<=hi[0] and lo[2]<=z-.7<=hi[2] for lo,hi in (fs.bounds_source(u) for u in ("FA-302__001","FA-302__002"))), (x,z)
    # Parked, the whole sole support (cradle, mast and bogie) sinks into the rig-base
    # pit, below the rolling foot's sweep; pad tops end .6 m under the floor,
    # 0.205 m deeper with pallet #1 on top (leg-holder Revision 3.1).
    carrier["park_drop"]=r(SOLE_Y+.6+.205)
    # Sole pallet #1 rides the sole support: the support sits its thickness
    # below the sole; the pallet carries the foot (leg-holder Revision 3.1).
    carrier["pallet_offset"]=data["rail"]["pallet"]["thickness"]
    layout["foot_jig"]=foot_jig(data)
    for key in ["shin","fork","spar"]:
        mirrored=deepcopy(layout["crane"]["tasks"][key])
        mirrored.update(load_uid="R-"+mirrored["load_uid"],owner="right_leg",source_support=mirrored["source_support"]+"_right",title="Right "+mirrored["title"])
        mirrored["magnetic_points"]={name:[-at[0],at[1],at[2]] for name,at in mirrored["magnetic_points"].items()}
        mirrored["rack_contacts"]=[[-at[0],at[1],at[2]] for at in mirrored["rack_contacts"]]
        layout["crane"]["tasks"]["right_"+key]=mirrored
    for key,task in layout["crane"]["tasks"].items():
        if key not in ["shin","fork","spar","right_shin","right_fork","right_spar"]:continue
        base=key.removeprefix("right_")
        right=key.startswith("right_")
        x=r(LEG_RACKS["x"]+LEG_RACKS["at"][base][right])
        source_z=r(LEG_RACKS["z"]+(LEG_RACKS["right_z"][base] if right else 0))
        task["receiver_equipment"]="leg_rail"
        task["source_pose"]=pose([x,1.85,source_z],[90,0,0])
        # Member seats along the leg rig, from its home position.
        z=r(data["rail"]["home_z"]+{"shin":-3.705,"fork":0,"spar":.84}[base])
        task["receiver_pose"]=pose([LIMB_X,LYING_Y,z],[90,0,0])
        task.update(plan(position(task["source_pose"]),position(task["receiver_pose"]),lift=[up(4.15)],
            approach=[[0,4.15,.2],[0,0,.2],[0,0,0]]))
        task["up_y"]=6.88;task["console_position"]=data["crane"]["console"]
        task["overhead_y"]=23.0
        task["park_position"]=list(park)
    leg_member_rides(layout["crane"]["ride"]["routes"],layout["crane"]["tasks"],data)
    layout["crane"]["tasks"].pop("foot",None)
    layout["crane"]["tasks"]["foot_cradle"]=cradle_task(data,carrier,park)
    order=layout["crane"]["order"]
    # The cradle takes the foot's place in the hip-and-first-leg group: the hip
    # still goes before or after the first leg (the cradle trip opens that leg).
    if "foot_cradle" in order:order.remove("foot_cradle")
    order[0]=["foot_cradle" if key=="foot" else key for key in order[0]]
    if "foot_cradle" not in order[0]:order[0].insert(1,"foot_cradle")
    rides=layout["crane"]["ride"]["routes"]
    if "foot" in rides:rides["foot_cradle"]=rides.pop("foot")
    # The deck hangs CRADLE_DECK_Y under the beam. The magnets clamp on with the
    # beam 0.88 m over the cradle's frame, so the deck must stay above the floor
    # there: the prepared foot's -2.12, kept since the cradle replaced it, put
    # it 0.64 m under the floor and the pickup glide stalled (Phase 4 route
    # check). At the jig the deck lands 0.80 m up, 3.9 m out: clear of the kit
    # table.
    rides["foot_cradle"].update(side=[-1,0,0],offset=3.9,deck_y=CRADLE_DECK_Y)
    layout["crane"]["places"]["left_foot_store"]["supports"]=["foot_cradle_pad"]
    foot_bay_audit(layout,data)
    # Leg holder Revision 3.3: both pallet trips lift by the pallet's four lift
    # lugs with a four-leg spreader (rig adapter `sole_pallets`) whose legs hang
    # straight down outside the foot (|x| 0.875 against the foot's 0.73). The
    # bar rides 2.1 m over the lug tops, 0.6 m over the coarse foot top.
    pallet=data["rail"]["pallet"];lug=pallet["lugs"]
    lug_x=r((lug["x"][0]+lug["x"][1])/2);lug_top=r(-.002+lug["top"])
    lug_points={f"pallet_lug_{n}":[x,lug_top,r(pallet["centre"]+dz)] for n,(dz,x) in
                enumerate([(dz,x) for dz in [-lug["z"],lug["z"]] for x in [-lug_x,lug_x]],1)}
    root=carrier["root_offset"]
    pallet_rig=dict(endpoint_ids=["magnet_a","magnet_b","magnet_c","magnet_d"],magnetic_normal=[0,1,0],rig_adapter="sole_pallets",
                    rig_clearance=2.1,up_y=6.9,rack_contacts=[],console_position=data["crane"]["console"],overhead_y=23.0,
                    park_position=list(park),secured=dict(milestone=""),support="crane_rigging",payload="assembly",slot="")
    travel_y=5.0
    for owner,source in data["foot_storage"].items():
        # Pallet #2 under the prepared foot: its lugs in the foot's root frame.
        points={key:[at[0],r(at[1]-root[1]),r(at[2]-root[2])] for key,at in lug_points.items()}
        lift=r(travel_y-(source["position"][1]-root[1]))
        layout["crane"]["tasks"][owner]=dict(**deepcopy(pallet_rig),title="Prepared "+("left" if owner=="foot" else "right")+" foot",
            load_uid=owner,owner=owner,source_support=owner+"_store",
            receiver_support="foot_carrier",receiver_equipment="foot_carrier",follow_owner="left_leg" if owner=="foot" else "right_leg",
            magnetic_points=points,spreader_points=[[at[0],0,at[2]] for at in points.values()],
            source_pose=source,receiver_pose=carrier["source_pose"],
            **plan(position(source),position(carrier["source_pose"]),lift=[up(lift)],approach=[up(lift),up(.08),[0,0,0]],order="zx"),
            approach=dict(axis=[0,-1,0],distance=.08))
    # Empty pallet #1 from the foot rig at the dispatch (after foot T06) to its
    # rest beside the right-foot store: the reverse of the right foot's carry,
    # then across over the store to the rest. The lift's second point turns at
    # the store's x, short of the orientation balcony (x -10.87); a ridden
    # lift ends at the first point (crane_ride `lift_through`).
    sole=data["foot_dispatch"]["sole_source"];rest=data["pallet_rest"]
    rise=r(travel_y-sole["position"][1])
    turn=[r(data["foot_storage"]["right_foot"]["position"][0]-sole["position"][0]),rise,0]
    layout["crane"]["tasks"]["empty_pallet"]=dict(**deepcopy(pallet_rig),title="Empty pallet",
        load_uid="sole_pallet",owner="sole_pallet",source_support="foot_rig_pallet",source_equipment="foot_carrier",
        receiver_support="pallet_rest",receiver_equipment="sole_pallets",
        magnetic_points=lug_points,spreader_points=[[at[0],0,at[2]] for at in lug_points.values()],
        source_pose=sole,receiver_pose=rest,
        **plan(position(sole),position(rest),lift=[up(rise),turn],
               approach=[up(r(travel_y-rest["position"][1])),up(.08),[0,0,0]],order="zx"),
        approach=dict(axis=[0,-1,0],distance=.08))
    if "empty_pallet" not in order:order.insert(order.index("right_foot"),"empty_pallet")
    right_foot_ride(rides["right_foot"],position(carrier["source_pose"]))
    # Its ride: the right foot's.
    rides["empty_pallet"]=deepcopy(rides["right_foot"])
    store_place=layout["crane"]["places"]["right_foot_store"]
    if "pallet_rest" not in store_place["supports"]:store_place["supports"].append("pallet_rest")
    layout["crane"]["tasks"]["pelvis"]=dict(title="Hip assembly",payload="assembly",load_uid="pelvis",owner="pelvis",slot="",
        source_support="bulky_fixture",source_equipment="module_supports",support="crane_rigging",receiver_support="pelvis_gantry",receiver_equipment="module_supports",
        secured=dict(milestone=""),endpoint_ids=["magnet_a","magnet_b","magnet_c","magnet_d"],
        magnetic_points={f"pelvis_eye_{i}":[x,.75,z] for i,(x,z) in enumerate([(x,z) for x in [-1.15,1.15] for z in [-.70,.70]],1)},
        spreader_points=[[x,0,z] for x in [-1.35,1.35] for z in [-.90,.90]],
        source_pose=bulky["pelvis"],receiver_pose=data["bulky_fixture"]["receiver_pose"],
        **hip_delivery_plan(position(bulky["pelvis"]),position(data["bulky_fixture"]["receiver_pose"])),
        approach=dict(axis=[0,-1,0],distance=.12),rig_clearance=2.05,up_y=14.0,rack_contacts=[],
        console_position=data["crane"]["console"],overhead_y=23.,park_position=list(park))
    # The left shoulder lies far to the rider's right, past the platform's
    # controls: this trip's rider arrives beside them, where they hide none of it.
    rides["left_arm"]["standing"]=[.25,-.3]
    hip_tasks(layout,data,park)
    deck_lamps=armour_tasks(layout,data,park)
    import author_engine_fit
    author_engine_fit.crane_tasks(layout,data,park)
    import chamber_crane
    chamber_crane.crane_tasks(layout,data,park)
    import engine_crane
    engine_crane.crane_tasks(layout,park)
    import bell_crane
    bell_crane.crane_tasks(layout,park)
    chest_base_tasks(layout,data,park)
    import chest_on_waist
    chest_on_waist.flight(layout["crane"], robot, data["crane"]["console"], park)
    core_common=dict(payload="assembly",load_uid="power_core",rig_adapter="core_guide",support="crane_rigging",endpoint_ids=["magnet_a","magnet_b"],
        magnetic_points={"core_front":[0,.58,-.15],"core_aft":[0,.545,1.245]},
        point_ends={"core_front":"magnet_a","core_aft":"magnet_b"},endpoint_labels={"magnet_a":"forward magnetic connector","magnet_b":"aft magnetic connector"},
        handle_points={"core_front":[.42,.32,-.15],"core_aft":[0,.545,1.245]},
        spreader_points=[[0,0,-.65],[0,0,.65]],rig_center_offset=[0,0,.0525],rig_clearance=1.17,up_y=20.22,rack_contacts=[],
        console_position=data["crane"]["console"],overhead_y=23.,park_position=list(park))
    # The core guide's entry, 2.2 m behind the core's docked axis.
    core_entry=[robot["core_axis"][0],robot["core_axis"][1],r(robot["core_axis"][2]+2.2)]
    layout["crane"]["tasks"]["core"]=dict(**deepcopy(core_common),title="Core to rear dock",owner="chest",slot="core",
        source_support="core_saddles",source_equipment="module_supports",guided_receiver="core_guide",receiver_equipment="core_guide",
        secured=dict(milestone="core_seated"),source_pose=bulky["core"],receiver_pose=pose(core_entry),
        # Prepared chest top is Y16.98, including its neck. Core bottom at
        # Y17.53 clears it by .55; the bridge/spreader stay below Y20.3.
        # Descend .4 m behind the guide entry before the existing guided approach.
        **plan(position(bulky["core"]),core_entry,lift=[up(16.7)],
            approach=[[0,0,.4],[0,0,0],[0,0,0]],order="xz"),
        approach=dict(axis=[0,0,-1],distance=0))
    layout["crane"]["tasks"]["backpack_store"]=dict(payload="assembly",load_uid="backpack",support="crane_rigging",
        title="Backpack to Heavy Module Bay",owner="backpack",slot="",source_support="backpack_store",receiver_support="bulky_fixture",
        receiver_equipment="module_supports",receiver_contact=True,secured=dict(milestone=""),
        endpoint_ids=["magnet_a","magnet_b"],magnetic_points={"backpack_left":[-.72,.88,1.4],"backpack_right":[.72,.88,1.4]},
        magnetic_normal=[0,1,0],
        spreader_points=[[-.72,0,0],[.72,0,0]],rig_clearance=1.2,rig_min_height=2.08,sweep_rig=True,exact_receiver=True,
        up_y=20.08,overhead_y=23.,rack_contacts=[],console_position=data["crane"]["console"],park_position=list(park),
        source_pose=data["backpack_storage"],receiver_pose=bulky["backpack"],
        **plan(position(data["backpack_storage"]),position(bulky["backpack"]),lift=[up(4.65)],
            approach=[up(4.65),up(.13),[0,0,0]],order="zx"),
        approach=dict(axis=[0,-1,0],distance=.13))
    backpack=deepcopy(layout["crane"]["tasks"]["backpack_store"])
    backpack.update(title="Backpack to hinges",owner="chest",slot="backpack",source_support="bulky_fixture",source_equipment="module_supports",
        receiver_equipment="backpack_hinge",guided_receiver="backpack_hinge",secured=dict(milestone="backpack_retained"),
        source_pose=bulky["backpack"],receiver_pose=pose(data["backpack"]["hinge_seat"]),
        **plan(position(bulky["backpack"]),data["backpack"]["hinge_seat"],lift=[up(16.75)],
            approach=[up(2.1),up(.2),[0,0,0]],order="xz"),
        approach=dict(axis=[0,-1,0],distance=.2))
    data["backpack"]["route_positions"]=backpack["route_positions"]
    backpack.pop("receiver_support");backpack.pop("receiver_contact")
    layout["crane"]["tasks"]["backpack"]=backpack
    layout["crane"]["tasks"]["cassette"]=dict(payload="assembly",load_uid="arm_cassette",support="crane_rigging",
        title="Arm rig to Limb Bay",owner="arm_cassette",slot="",source_support="cassette_park",source_equipment="arm_cassette",
        receiver_support="cassette_station",receiver_equipment="arm_cassette",receiver_contact=True,rig_adapter="arm_cassette",
        secured=dict(milestone=""),endpoint_ids=["magnet_a","magnet_b","magnet_c","magnet_d"],
        magnetic_points={f"cassette_pad_{i}":[x,.89,t] for i,(t,x) in enumerate([(t,x) for t in [1.35,6.05] for x in [-.9,.9]],1)},
        magnetic_normal=[0,1,0],spreader_points=[[x,0,z] for z in [-2.35,2.35] for x in [-1.1,1.1]],
        rig_clearance=2.21,up_y=7.9,overhead_y=23.,rack_contacts=[],console_position=data["crane"]["console"],park_position=list(park),
        source_pose=pose([ARM_PARKING_X,0,ARM_PARKING_Z]),receiver_pose=pose([LIMB_X,0,ARM_STATION_Z]),
        # Landing target over the parking: the approach carries the rig down the bay.
        **plan([ARM_PARKING_X,0,ARM_PARKING_Z],[LIMB_X,0,ARM_STATION_Z],lift=[up(CASSETTE_LIFT)],approach=[up(CASSETTE_LIFT),[0,0,0]]),
        approach=dict(axis=[0,-1,0],distance=0))
    arm_station=data["arm_delivery"]["source_shoulder"]
    for side,sign in [("left",-1),("right",1)]:
        uid=side+"_arm"; center=data["robot"]["shoulders"][0 if sign<0 else 1]
        offset=data["arm_delivery"]["approach_distance"]
        before=[center[0]+sign*math.sin(math.pi/12)*offset,center[1]-math.cos(math.pi/12)*offset,center[2]]
        layout["crane"]["tasks"][uid]=dict(payload="assembly",load_uid=uid,support="crane_rigging",title=side.title()+" arm to shoulder",
            owner="chest",slot=uid,source_support="arm_cassette",source_equipment="arm_cassette",guided_receiver=side+"_shoulder",
            receiver_equipment=side+"_shoulder",rig_adapter=side+"_shoulder",secured=dict(milestone=uid+"_retained"),
            endpoint_ids=["magnet_a","magnet_b","magnet_c","magnet_d"],
            magnetic_points={f"{uid}_pad_{i}":[x,.10,t] for i,(t,x) in enumerate([(t,x) for t in [.75,4.40] for x in [-.68,.68]],1)},
            handle_points={f"{uid}_pad_{i}":[x,.10,t] for i,(t,x) in enumerate([(t,x) for t in [.75,4.40] for x in [-.72,.72]],1)},
            rig_clearance=1.25,up_y=20,overhead_y=23.,rack_contacts=[],console_position=data["crane"]["console"],park_position=list(park),
            source_pose=pose(arm_station),receiver_pose=pose(center,[75,sign*90,0]),
            # Upend, yaw and splay over the rig, carry forward, then approach
            # the shoulder from in front of the robot.
            **plan(arm_station,center,lift=[up(8.05)]*4,
                approach=[[before[0]-center[0],before[1]-center[1],r(data["arm_delivery"]["forward_z"]-center[2])],
                          [before[i]-center[i] for i in range(3)],[0,0,0]],order="zx",
                rotations=dict(source=[0,0,0],lift=[[0,0,0],[90,0,0],[90,sign*90,0],[75,sign*90,0]],carry=[75,sign*90,0])),
            sweep_radius=7.6,exact_receiver=True,needs_front=["lower"],approach=dict(axis=[0,0,0],distance=offset))
    right=deepcopy(layout["crane"]["tasks"]["right_arm"]);carry=up(r(RIGHT_ARM_CARRY-arm_station[1]))
    for key in ["guided_receiver","source_equipment","needs_front"]:right.pop(key)
    right.update(title="Right arm to arm rig",owner="right_arm",slot="",source_support="right_arm_store",receiver_support="arm_cassette",
        receiver_equipment="arm_cassette",receiver_contact=True,secured=dict(milestone=""),
        source_pose=pose(data["arm_delivery"]["right_store_shoulder"]),receiver_pose=pose(arm_station),
        # Landing target over the arm parking: the approach carries it down the bay
        # over the Foot cradle's raised clamp beams, the leg rig's foot clamp and
        # its portal, which the hanging hand passed 140 mm into at 7.0.
        **plan(data["arm_delivery"]["right_store_shoulder"],arm_station,lift=[carry],
            approach=[at(data["cassette"]["parked_shoulder"],carry),carry,[0,0,0]],
            rotations=dict(source=[0,0,0],lift=[[0,0,0]],carry=[0,0,0])))
    layout["crane"]["tasks"]["right_arm_store"]=right
    # The deck hangs on the hall's side of the arm, as the left arm's does: on
    # the other side it hung outside the east wall at the store, so the ride was
    # refused at the wall and nothing else fetches the arm (F10, 2026-12-26).
    layout["crane"]["ride"]["routes"]["right_arm_store"].update(side=[-1,0,0],offset=3.35)
    # East of the arm rig its deck came down through the parked left walkway's
    # guard rail and floor (F10, 2026-12-26). Nearer the rig, the controls hide a
    # lifting point (crane_controls_test), so the deck hangs west, as the arms' does.
    layout["crane"]["ride"]["routes"]["cassette"].update(side=[-1,0,0])
    from author_pauldrons import routes
    layout["workshop"]=data
    routes(layout)
    module_store_rides(layout["crane"]["ride"]["routes"])
    for task in layout["crane"]["tasks"].values():
        if task["owner"]=="chest":task["owner"]=chest_on_waist.BASE
    landing_lamps(layout,deck_lamps)
    return layout


# The heavy module rig's two feet (their tops) and the chest lift frame's front bar.
RIG_FOOT, LIFT_BAR = .24, dict(y=.9, z=10.98, x=(-7.7,-7.1))


def landing_lamps(layout, on_decks):
    """Where each trip's two landing lamps stand, their bases flat on the rig, deck
    or floor its load comes down to, beside its way in and in the rider's sight.
    A trip not named here has none: over the leg rig and on the robot nothing
    solid is that near the landing, and lamps in the air looked like loose parts
    (playtest 2026-12-29, PT14). The landing ghost marks every trip. `on_decks`:
    the armour's, on the gantry's walkways (author_leg_armour.py `lamps`)."""
    bay_x, bay_z = HEAVY_BAY
    front = [[r(bay_x+x),RIG_FOOT,r(bay_z+1.2)] for x in (-.65,.65)]
    hip = [[r(bay_x+x),RIG_FOOT,r(bay_z+.95)] for x in (-.55,.65)]  # clear of the hip's columns
    head = GRIP["head"]
    robot = layout["workshop"]["robot"]["origin"]
    places = dict(
        pelvis=[[r(robot[0]+s*(head["x"][0]+head["x"][1])/2),r(robot[1]+head["z"][1]),r(robot[2]-(head["y"][0]+head["y"][1])/2)] for s in (-1,1)],
        hip_bearing=hip, hip_yaw=hip, hip_lean=hip,
        # The platform hangs north of the stands: the floor before them.
        **{key:[[r(at+x),0,r(bay_z-1.05)] for x in (-.65,.65)] for key,at in (("socket_l",bay_x-1.1),("socket_r",bay_x+1.1))},
        backpack_store=[[r(bay_x+.85),RIG_FOOT,r(bay_z+z)] for z in (0,1.3)],
        **{key:[[x,LIFT_BAR["y"],LIFT_BAR["z"]] for x in LIFT_BAR["x"]] for key in ("side_beam_1","side_beam_2","cross_beam_1")},
        # On the floor beside the arm rig and the pallet rest, and on the Foot cradle's floor plate.
        **{key:[[r(LIMB_X-1.21),0,z] for z in (12.77,14.36)] for key in ("cassette","right_arm_store")},
        **{key:[[r(LIMB_X-.98),.012,z] for z in (4.4,5.4)] for key in ("foot_cradle","right_foot")},
        # On the front corners of Workbench 4, outside the rings.
        **{f"wedge_{i}":[[r(at["x"]+x),bench["top"],r(at["z"]+.34)] for x in (-.55,.55)] for bench in layout["workshop"]["parts_hall"]["benches"] if bench["id"]=="bench_4" for i,at in enumerate(bench["stations"],1)},
        # On the low bed's near corners by the chamber, clear of its stools.
        **{f"{trip}_{i}":[[r(at+x),chamber_storage.DECK,2.5] for x in (-.45,.45)] for trip in ("chamber_over","rings_over") for i,at in enumerate(chamber_storage.FLARES,1)},
        # On the engine cart's near corners.
        flange_1=[[r(engine_stands.CART[0]+x),.29,r(engine_stands.CART[2]-.62)] for x in (-.55,.55)],
        empty_pallet=[[r(PALLET_REST[0]-1.25),0,r(PALLET_REST[1]+z)] for z in (-1,1)])
    for key, ride in layout["crane"]["ride"]["routes"].items():
        seat = layout["crane"]["tasks"][key]["receiver_pose"]["position"]
        ride["lamp_offsets"] = on_decks.get(key) or [[r(a-b) for a,b in zip(at,seat)] for at in places.get(key,[])]


def module_store_rides(rides):
    """Keep the pauldron riders clear of the gantry on approach.
    The backpack rider travels east of the store, then south of the
    heavy module rig to clear the hip gallery's east deck."""
    rides["left_pauldron"].update(offset=2.3)
    rides["right_pauldron"].update(side=[1,0,0],offset=3.65)
    rides["backpack_store"].update(side=[1,0,0])
    rides["backpack"].update(side=[0,0,1])


def shell_audit(data):
    """Every bay inside the hall and every plate fixed to a real member."""
    x0,x1,z0,z1=zones.INTERIOR
    for key,bay in data["bays"].items():
        b=bay["bounds"]
        assert b[0]>=x0-1e-6 and b[1]<=x1+1e-6 and b[2]>=z0-1e-6 and b[3]<=z1+1e-6, ("bay outside the hangar", key, b)
    assert data["plates"].keys() <= {part["id"] for part in data["solids"] if part["solid"]}


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check",action="store_true")
    args=parser.parse_args()
    authored=contract()
    audit(authored)
    shell_audit(authored)
    layout=json.loads(PATH.read_text())
    expected=delivery_inputs(json.loads(PATH.read_text()),authored)
    expected["workshop"]=authored
    if args.check:
        assert PATH.read_text()==json.dumps(expected,indent=2,ensure_ascii=False)+"\n", "Regenerate with author_workshop_blockout.py"
    else:
        PATH.write_text(json.dumps(expected,indent=2,ensure_ascii=False)+"\n")
    print(f"WORKSHOP_BLOCKOUT PASS: {len(authored['solids'])} solids, {len(authored['groups'])} equipment frames; byte equality={args.check}")
    # The zone grid, aisles, corridors and flow (organisation strategy rule 5).
    import workshop_zones
    workshop_zones.audit(expected, json.loads((ASSETS/"hip-workshop.json").read_text()))
