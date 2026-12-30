"""The left arm's design as data for modelling: which pieces a run holds, their solids and holes, places and neighbours. The chest's tool, models/chest/src/chest.py, asks it for all of these.

Read from design/arms/parts every time, so a changed size there reaches the models. Pure Python; Blender is not needed.

    python3 models/arms/src/design.py          writes models/arms/parts.csv, prints one line a run and what one arm comes to in triangles
    python3 models/arms/src/design.py RUN      the run's table for its brief
    python3 models/arms/src/design.py groups   writes design/arms/model-briefs/groups.csv: every number, who makes it and in what
Arm axes in metres: X = e, out; Y = f, forward; Z = -t, so the shoulder ball is at 0 and the elbow at Z -3. A motor and a wrist ram are drawn in their own axes.
"""
import copy, csv, os, re, sys
sys.dont_write_bytecode = True
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '../../..'))
DESIGN = os.path.join(ROOT, 'design/arms/parts')
sys.path[:0] = [DESIGN, os.path.join(ROOT, 'models/tools')]
import kit
sys.path.insert(0, DESIGN)
import solids as _read; _read.FLATS = True          # a hexagon is as wide as its flats, for whatever passes beside it
from solids import solid, solids          # before any machine: it marks the kit's shapes as they are drawn
import whole                               # the arm's own; the boosters' folder has one of that name, and copies puts that folder on the path
assert os.path.dirname(os.path.abspath(whole.__file__)) == DESIGN, whole.__file__
import copies, models

# What is modelled in one go: name of the .blend, what is in it, its numbers. A right and a left are one drawing.
RUNS = [
    ('arms_clip_skins', 'Open skins and integral catches', '265 266 697'),
    ('arms_clip_seats', 'Floating plate, keeper and split guide sleeve', '267 268 147'),
    ('arms_bone_box', 'The arm bone: neck, its plate, the four walls, ribs, foot', '152 151 153 156 157 158 154 155 159'),
    ('arms_axle', 'Both hollow elbow axles', '257'),
    ('arms_elbow_forged', 'The elbow: forked lower bone, link, drum, drum cap, gear', '252 255 259 261 254'),
    ('arms_frame', 'The forearm frame: eye, heel, rails, valve bridge, wrist seat, cooler arm, pilot, socket', '331 332 333-I 333-O 337 345 346 338 340'),
    ('arms_tray', 'The tray: bed, valve blocks and what goes in them, eyes and bars', '381 387 388 385 396 395 393 390 389 382'),
    ('arms_cooler_pump', 'The cooler: casting, pump, shuttle, windings, junction', '431 439 436 437 442 432 433 457'),
    ('arms_cooler_core', 'The cooler: tank, headers, finned tubes, fan', '447 449 448 443-A 443-B 444 451 454 455 453 456'),
    ('arms_gauntlet', 'The gauntlet, outside: both leaves, intake rim and vane, spine, elbow shield, brow, guard cheeks', '735 736 739 740 729 730 731 732 733 759 760'),
    ('arms_shells_upper', 'Upper armour, skirt and wrist: front shield, cheek, skirt sector, shutter, apron, cuff, rolling lip', '723 724 748 750 752 746 747 758'),
    ('arms_shells_frame', 'What carries the shells: saddle jaw, rail, rail hook, draw plates, outrigger, hinge foot, slide case', '721 722 725 726 727 728 734 743'),
    ('arms_wrist_drive', 'The wrist, twisting drive: twist plate, vane housing, divider, rotor, vane, liner, gland', '461 463 465 466 467 468 469'),
    ('arms_wrist_joint', 'The wrist, joint: fork spider, hollow neck, ball, socket half, ram foot, upper pivot, boot', '470 471 472 473 475 477 480'),
    ('arms_wrist_ram', 'The wrist ram: rod, piston, barrel, fork head, pivot, jaws, line', '511 512 515 517 518 519 526 527-A 527-B'),
    ('arms_motor_body', 'The shoulder motor, body: tube, guide tube, nose, plates, eyes, slide, strip', '126 135 142 118 110 128 129 131 139'),
    ('arms_motor_core', 'The shoulder motor, inside: gears, stator, coils, shaft, brake', '108 109 112 113 115 120 121 122 123 124'),
    ('arms_pauldron_skins', 'The pauldron, outside: cheeks, brows, skirts, tips, roof, slope, nose plates', '681 683 688 691 690 693 694 695 696'),
    ('arms_pauldron_frame', 'The pauldron, frame: trusses, feet, crosshead, beam, nose rail, leg ribs', '676 675 674 677 678 679 680'),
    ('arms_pauldron_drum', 'The pauldron, drum and pads: hoops, staves, pillars, cushion', '671 673 672 682 689 692 687'),
    ('arms_hand_armour', 'The hand\'s armour: back plate, knuckle guard, thumb plates and cap', '638 639 599 600 602'),
    ('arms_finger_armour', 'The fingers\' armour: first cover, middle cover, tip and knuckle covers', '563 564 565 568'),
    ('arms_finger_bones', 'The fingers\' side cheeks: first, first of the outer fingers, middle, tip', '551 561 552 553'),
    ('arms_finger_ends', 'The fingers\' foot, fingertip and bridge', '555 562 550'),
    ('arms_palm_cases', 'Palm covers', '643 644 645'),
    ('arms_palm_plate', 'The palm: wrist plate, thumb post, heel post', '621 623 622'),
    ('arms_palm_frame', 'The palm: rails, knuckle blocks, bevel bracket, socket beam', '627 626 628 640 629'),
    ('arms_thumb', 'The thumb\'s own bones: yoke, knuckle, cheeks, flange, wall', '594 595 596 592 593'),
    # The finger author reads only arms_finger_* deliveries. Keep the hand
    # runs last so the shared stock table still names their originals.
    ('arms_finger_drive', 'Finger gearing, quadrant and grip for the bench', '541 545 546 547 548 558 559 560'),
    ('arms_finger_fittings', 'Finger journal and bronze bearings', '542 554 556'),
    ('arms_finger_electrics', 'Sealed finger motor, turn sensor and leads', '543 544 557 569'),
    ('arms_finger_rings', 'Lead grommet and shaft retainer', '549 567'),
    ('arms_hand_grip', 'What the hand grips with: liner, rubber pads and their shoes', '624 625 559 558 560 598'),
    ('arms_hand_drive', 'The knuckle drives: quadrant, worm, worm gear, motor gear, drive plate, sweep wheel', '548 545 547 546 541 591'),
]
OWN_AXES = ('motor', 'wram')
_units = whole.load(); SUBS_ = {n: _units[whole.COPIES.get(n, (n,))[0]] for n in whole.SOURCES}
SUBS_['finger_short'] = _units['finger+420']
UNITS = {n: len(whole.COPIES.get(n, (n,))) for n in whole.SOURCES}; UNITS.update(finger=2, finger_short=2)
import finger                              # it draws both fingers at the third one's place; the short one goes to its own, or it stands in the long one and every cover seems to touch itself
for p in SUBS_['finger_short'].pieces: p.placed = [q.moved((0, finger.ROW[3]-finger.ROW[2], 0)) for q in p.placed]
for n in SUBS_: SUBS_[n] = copy.copy(SUBS_[n]); SUBS_[n].units = UNITS[n]          # two long fingers and two short, not four of each
PAIRS = {r['part_no'][:-2] for n in whole.SOURCES for r in csv.DictReader(open(os.path.join(DESIGN, n+'.csv'), encoding='utf-8')) if re.fullmatch(r'AR-\d+-[RL]', r['part_no'] or '')}
copies.use(SUBS_, RUNS, 'AR-', 'models/arms', PAIRS)
from copies import FOLDER, ORDER, WHERE, PIECES, PLACED, PREFIX, RUN, SUBS, both, budget, first, of, place, soft
LISTED = {id(q): i for i, (_, q) in enumerate(PLACED)}          # which of two pieces on one page goes on first: the order of the design's list, as its own check builds them


def count(pn): return sum(SUBS[n].units for n, _ in of(pn))          # fingers and thumb share numbers, so the first machine's copies aren't enough
copies.count = count
# Brief 09 prices a continuous four-metre hose, including the shared
# bend rings along all 96 chords, as one piece of stock.
copies.FORGED['AR-526'] = 4000
# Seat-driven export allocations. See briefs 08a, 08b, 03b and 09.
copies.FORGED.update({'AR-461': 6000, 'AR-469': 3700,
                      'AR-470': 4000, 'AR-471': 4800, 'AR-472': 6000, 'AR-480': 6000,
                      'AR-108': 3000, 'AR-109': 480, 'AR-112': 2400, 'AR-123': 1800,
                      'AR-512': 1800, 'AR-515': 6000, 'AR-517': 5600})
# 20: each moulding includes its own catching surfaces and linings.
copies.FORGED.update({'AR-265': 3200, 'AR-266': 3200, 'AR-697': 1800,
                      'AR-267': 2200, 'AR-268': 2000, 'AR-147': 1200})
# Structure that shows gets forged depth: about 2.3 times its plain solid, 6,000 at most, and never under the 1.6 times its plain solid that a round part gets (design/torso/backpack/model-briefs/runs.md, Triangles); see the briefs for each
copies.FORGED.update({'AR-151': 1620, 'AR-152': 4000, 'AR-153': 3000, 'AR-154': 1200, 'AR-155': 2200, 'AR-156': 3000, 'AR-157': 3400, 'AR-158': 3000, 'AR-159': 3000,
                      'AR-252': 11140, 'AR-255': 6000, 'AR-259': 7120, 'AR-261': 2400, 'AR-254': 6160})
copies.FORGED.update({'AR-735': 5200, 'AR-736': 4600, 'AR-729': 5680, 'AR-730': 3800, 'AR-732': 3000, 'AR-733': 3000, 'AR-739': 3000, 'AR-740': 1200})          # the gauntlet: folded skins around the intake
# Parts that turn past each other: nothing may stand out past the drawing, so the design's own sweep of the bend (elbow.py, whole_fit.py) still holds. arms.py enforces it.
TIGHT = {pn: .0005 for pn in ('AR-252', 'AR-255-R', 'AR-255-L', 'AR-255', 'AR-259', 'AR-261', 'AR-254')}
TIGHT['AR-252'] = .0015        # its own solid stands 1 mm out inside the cable passage's mouth, where two round holes meet
# How much of a part's outer edge may stay square (edges.py), None for every part not named; the boxes, (lo, hi) in the run's axes, whose edges a brief keeps square, so nobody counts them; and parts whose covered edges count too, since they lie loose on the bench first.
SQUARE_LEFT = {None: .35, 'AR-254': 1}          # the chest's finished mounts have 0 to 39% left; a gear's rim is all teeth
_all, _t = (-9, 9), .0006
def _box(x=_all, y=_all, z=_all): return tuple(zip(*(v if isinstance(v, tuple) else (v-_t, v+_t) for v in (x, y, z))))
_tabs = [_box(**{a: (-.0315, .0315), b: c}) for a, b in ('xy', 'yx') for c in ((.1345, .151), (-.151, -.1345))]
def _side(x): return [_box(y=.134), _box(y=-.134), _box(z=-1.55), _box(x=x*.13), _box(y=(-.1495, -.1345)), _box(x=tuple(sorted((x*.1495, x*.1305))), y=-.15)]          # what 153 and 158 cover, and all of a tab but its outer corner
SQUARE = {'AR-151': _tabs, 'AR-154': _tabs, 'AR-155': _tabs, 'AR-153': [_box(y=-.134), _box(z=-1.55)], 'AR-158': [_box(y=.134), _box(z=-1.55)], 'AR-156': _side(-1), 'AR-157': _side(1),
          'AR-152': [_box(z=-.235)], 'AR-159': [_box((-.0605, .0605), -.25)],                                              # the neck's shoulder; the foot rolls on the cart here
          'AR-255': [_box((.124, .181), (y-.015, y+.015), -2.945) for y in (-.585, -.445)]}                                # the line guides hook over here
SQUARE.update({'AR-259': [_box((.234, .476)), _box(.52, (.068, .332), (-2.882, -2.618))], 'AR-261': [_box(.585)]})          # inside the joint: the drum's waist, its mouth, the cap's lip
LOOSE = {'AR-151', 'AR-154', 'AR-155'}
GROOVED = {'AR-259': [_box((.5255, .5325))]}          # what a brief cuts out of a seat, so it needn't stay: the drums roll on each other along their rims, and brief 02 runs a groove round there, clear of the mast's shoes at X 534 to 610
def _thread(u, v, span, r, deep, *bore, axis='y'):
    """The box of a thread along `axis`: its middle in the two other axes, from where to where, its radius, how deep a groove may go at most, and the radius of a bore that stays."""
    def square(r, y=_all): c = {k: (m-r-_t, m+r+_t) for k, m in zip('xyz'.replace(axis, ''), (u, v))}; return _box(**{axis: y, **c})
    return [(*square(r, span), deep, *((axis, u, v, b+_t) for b in bore))]          # the bore is round: a square's corners would reach past the crests
GROOVED.update({'AR-338': _thread(-.202, -3.916, (.1791, .205), .010, .0015),               # run 05c cuts a thread one can see: V rings, 1.2 deep, where the bridge's own thread lies. (lo, hi, how deep at most, what stays inside it): the free end, the hexagon, the packing's seat and the bore lie outside
                'AR-340': _thread(-.1386, -3.965, (.1931, .205), .021, .0014, .0125),       # and 1.0 deep
                # run 13, the same: each box ends short of the free end and of the seat behind the thread, and its limit is .3 more than the brief asks
                'AR-152': _thread(0, 0, (.2435, .2837), .060, .0049, .040, axis='z'),
                'AR-168': _thread(0, 0, (.2933, .3192), .1098, .0033, axis='z'),            # batch_sets.py cuts this one
                # 02c: only the threaded lengths, excluding the bearing
                # shoulders, lead chamfers and the through bore.
                'AR-257': [box for span in ((-.5985,-.560),(.560,.5985))
                           for box in _thread(.200,-2.750,span,.079,.0035,.035,axis='x')],
                # 08b: four 2 mm square grooves on the far cheek only.
                'AR-477': [box for i in range(4)
                           for box in _thread(.440,-4.350,(.035+i*.0045,.037+i*.0045),.020,.0015)],
                'AR-261': _thread(.200, -2.750, (.5852, .6095), .125, .0039, .114, axis='x'),
                'AR-382': _thread(-.1386, -3.965, (.2543, .2669), .012, .0018, .007),
                'AR-390': [b for x in ((.0821, .0915), (.1455, .1609)) for b in _thread(.480, -3.870, x, .018, .0021, .014, axis='x')],
                'AR-395': _thread(-.169, -3.814, (.3301, .3550), .008, .0018),
                'AR-433': _thread(.660, -.100, (-3.9099, -3.8905), .016, .0019, axis='z'),
                'AR-449': _thread(.822, -.310, (-3.7699, -3.7605), .097, .0023, .0104, axis='z'),
                'AR-453': _thread(.025, -4.440, (.8545, .8679), .006, .0018, axis='x')})
ROOM = 1.6                 # as on the boosters: a round part may have this many times its plain solid's triangles


# The forearm's frame and tray (briefs 05 and 10). The eye turns inside the links and rides on the cart's rollers: nothing stands out there.
copies.FORGED.update({'AR-331': 6000, 'AR-332': 3000, 'AR-333-I': 4000, 'AR-333-O': 4600, 'AR-337': 7500, 'AR-345': 7000, 'AR-346': 1620,
                      'AR-381': 8800, 'AR-387': 2400, 'AR-388': 2400, 'AR-385': 1400, 'AR-396': 1400, 'AR-395': 1500, 'AR-393': 900, 'AR-382': 1300, 'AR-390': 1700, 'AR-389': 2560,
                      'AR-431': 9000, 'AR-439': 2400, 'AR-442': 2400, 'AR-447': 4400, 'AR-449': 2300, 'AR-443-A': 2400, 'AR-443-B': 2400, 'AR-451': 2400, 'AR-454': 1800, 'AR-455': 700, 'AR-448': 1800,
                      'AR-432': 820, 'AR-433': 1100, 'AR-453': 1000, 'AR-457': 900, 'AR-436': 4200, 'AR-437': 4200, 'AR-338': 1500, 'AR-340': 1500, 'AR-444': 1640})
TIGHT.update({pn: .0005 for k in ('arms_clip_skins','arms_clip_seats') for pn in RUN[k]})
TIGHT['AR-331'] = .0005
LOOSE |= {'AR-332', 'AR-333-I', 'AR-333-O', 'AR-333', 'AR-337', 'AR-346', 'AR-381', 'AR-387', 'AR-388', 'AR-431', 'AR-439', 'AR-443-A', 'AR-443-B', 'AR-451', 'AR-457'}          # each hangs or lies alone before a neighbour covers its edges
# The upper shells and what carries them (briefs 12b and 12c).
copies.FORGED.update({
    'AR-723': 3000,   # raised fields, bays and end slots on an 800 shield
    'AR-724': 4000,   # fields, bays and a cored standoff
    'AR-748': 4000,   # five fields, many bays, 17 holes
    'AR-750': 3600,   # 14 holes and slots plus sunk fields and bays
    'AR-752': 3600,   # as 750, with raised fields
    'AR-746': 3400,   # a half ring of 100 corners, 13 holes, pockets
    'AR-747': 8220,   # twelve folds in one turn of 72 sides: fewer leave the rings' round shape
    'AR-721': 3400,   # 16 holes and pockets on every face
    'AR-722': 2200,   # pockets on four faces
    'AR-728': 2200,   # long bores, counterbores and head-block pockets
    'AR-734': 1600,   # two round lugs, six holes: 840 is too few
    'AR-743': 1600,   # long bore, slot and five small holes: 840 is too few
})
TIGHT.update({
    'AR-746': .0005,  # slides with the skirt inside the leaves, over the wrist
    'AR-747': .0005,  # a moulded part, exactly as drawn
    'AR-750': .0005,  # 0 to the skirt behind, 10 to the apron in front
    'AR-734': .0005,  # a door knuckle turns 3 mm from its lugs
    'AR-743': .0005,  # the crosshead and keeper move beside it
    **{pn: .0095 for pn in ('AR-748', 'AR-748-R', 'AR-748-L', 'AR-752')},   # slides too, but has 22 mm or more in front of its 9 mm fields
})
SQUARE_LEFT['AR-747'] = 1                                   # 1.5 mm folds take no broken edge
SQUARE.update({pn: [_box(y=0)] for pn in ('AR-746', 'AR-748', 'AR-748-R', 'AR-748-L')})   # the two halves butt on Y 0
for _pn in ('AR-748', 'AR-748-R', 'AR-748-L'): SQUARE[_pn] = [*SQUARE[_pn], _box(.86, .458)]          # the strip the shutter slides on
SQUARE.update({pn: [_box((.179, .305), (-.216, .111), (-3.7556, -3.7494))] for pn in ('AR-725', 'AR-725-R', 'AR-725-L')})   # the 5 mm stop plate
LOOSE |= {'AR-746',                                          # built up in the split wrist fixture before the skirt covers it
          'AR-721', 'AR-721-R', 'AR-721-L', 'AR-722',        # carried and clamped alone, then covered by the shields
          'AR-725', 'AR-725-R', 'AR-725-L', 'AR-726', 'AR-727',   # hooks and tie plates, picked up alone
          'AR-728', 'AR-728-R', 'AR-728-L', 'AR-734', 'AR-743'}   # small carriers, handled alone
# The pauldron (briefs 07a to 07c).
copies.FORGED.update({'AR-676': 5600, 'AR-675': 3000, 'AR-674': 4200, 'AR-677': 3400, 'AR-678': 3800, 'AR-679': 3600, 'AR-680': 3600})          # the pauldron's frame (07b-pauldron-frame.md)
copies.FORGED.update({'AR-672': 3600, 'AR-671': 4400, 'AR-673': 4400, 'AR-682': 700})          # its drum and the short pillars (07c-pauldron-drum.md)
# The pauldron's armour: the back outline of these plates is no edge any more, since a wall or rim runs on from it (07a-pauldron-skins.md). Every other edge counts
SQUARE.update({'AR-681': [_box(y=.74)], 'AR-688': [_box(y=.80)], 'AR-691': [_box(y=-.86)], 'AR-690': [_box(y=.84)], 'AR-693': [_box(y=-.90)]})
SQUARE['AR-672'] = [_box(y=(.2455, .2585)), _box(y=(-.2585, -.2455))]          # its two long edges: each lies against the next stave, and a broken one would open a dark groove (07c-pauldron-drum.md)
SQUARE.update({'AR-676': [_box(y=.51)], 'AR-679': [_box(y=.55), _box(y=.59)], 'AR-680': [_box(y=-.55), _box(y=-.59)]})          # the frame's flanges and rims run on from these outlines (07b-pauldron-frame.md)

# The left hand (briefs 13a to 18). Every finger curls past its neighbours, the palm and the thumb: no part stands out past the drawing, so the design's own sweeps (finger.py, thumb.py, palm.py) still hold for what is shaped.
copies.FORGED.update({'AR-568': 1250, 'AR-602': 1300, 'AR-643': 1200, 'AR-644': 1200, 'AR-645': 1200})
copies.FORGED.update({'AR-638': 1400, 'AR-639': 2400, 'AR-563': 1600, 'AR-564': 1400, 'AR-565': 1300, 'AR-599': 1400, 'AR-600': 900,
                      'AR-555': 2700, 'AR-551': 3000, 'AR-561': 2900, 'AR-552': 2600, 'AR-553': 1600, 'AR-562': 1700, 'AR-550': 850,
                      'AR-621': 4200, 'AR-623': 4400, 'AR-622': 3400, 'AR-627': 3200, 'AR-626': 2600, 'AR-628': 2200, 'AR-640': 1400, 'AR-629': 3000,
                      'AR-594': 5400, 'AR-595': 2800, 'AR-596': 2500, 'AR-592': 1600, 'AR-593': 1300,
                      'AR-624': 1800, 'AR-625': 900, 'AR-559': 500, 'AR-558': 1000, 'AR-560': 900, 'AR-598': 800,
                      'AR-546': 1100, 'AR-591': 1000, 'AR-541': 620, 'AR-545': 2580, 'AR-547': 2380, 'AR-548': 1180})          # toothed: every tooth keeps its drawn corners, and the hub gets a turned form
SQUARE_LEFT.update({'AR-545': 1, 'AR-547': 1, 'AR-546': 1, 'AR-548': .99, 'AR-591': .99})          # worm, worm gear and motor gear are all teeth, as AR-254; the quadrant's and the sweep wheel's long edges beside the teeth still have to be broken
TIGHT.update({pn: .0005 for k in RUN if k.startswith(('arms_hand', 'arms_finger', 'arms_palm', 'arms_thumb')) for pn in RUN[k]})
LOOSE |= {'AR-555', 'AR-551', 'AR-561', 'AR-552', 'AR-553', 'AR-562', 'AR-621', 'AR-622', 'AR-623', 'AR-626', 'AR-627', 'AR-628', 'AR-594', 'AR-595', 'AR-596'}


def motors(splay=15):
    """The three shoulder motors as they hang in the bone's axes, brakes on, at delivery unless the run fits after docking."""
    import pauldron; return [('motor', q) for q in pauldron.motors((splay-15, 0, 0))]


def near(run, only=None):
    """Whatever may touch a run's parts, in that run's axes: the straight arm with everything on it, or a motor or wrist ram alone."""
    mine = [q for pn in only or RUN[run] for _, q in of(pn)]; own = {of(pn)[0][0] for pn in only or RUN[run]}; apart = own & set(OWN_AXES)
    if apart and len(own) > 1: raise SystemExit(f'{run}: its parts are drawn in several axes: {own}')
    lo = [min(min(q.lo[i], q.hi[i]) for q in mine)-.06 for i in range(3)]; hi = [max(max(q.lo[i], q.hi[i]) for q in mine)+.06 for i in range(3)]
    all_ = [(n, q) for n, q in PLACED if n in apart] if apart else [(n, q) for n, q in PLACED if n not in OWN_AXES]+motors(18.5 if 'covers' in own else 15)
    return [(n, q) for n, q in all_ if all(min(q.lo[i], q.hi[i]) < hi[i] and max(q.lo[i], q.hi[i]) > lo[i] for i in range(3))]


STEEL, FRAME, CHROME, OCHRE = ('machined steel', 'K.Steel'), ('dark steel', 'K.Frame'), ('bright steel', 'K.Chrome'), ('ochre', 'K.Ochre')
FINISH = {'frame': FRAME, 'dark': FRAME, 'steel': STEEL, 'yellow': OCHRE, 'ochre': OCHRE, 'ivory': ('off-white', 'K.Ivory'), 'cockpit': ('cockpit grey', 'K.Grey'), 'rubber': ('black rubber', 'K.Rubber'),
          'copper': ('copper', 'K.Copper'), 'brass': ('bronze', 'K.Bronze'), 'glass': ('blue glass', 'K.BlueGlass'), 'green': ('motor green', 'K.MotorGreen'), 'red': ('red', 'K.Red'), 'leather': ('leather', 'K.Leather')}      # as the boosters: bright yellow belongs to the workshop's machines
MADE = [('rubber', ('black rubber', 'K.Rubber')), ('harden|chrom|polish|spring|nickel', CHROME), ('stainless', STEEL)]
OTHER = {'AR-672': FRAME}          # the drum's staves are gunmetal in the approved picture


def finish(p):
    if re.match('[CHLN]-', p.pn): return STEEL                              # a screw or nut is bare steel, as on the foot, core and boosters
    return OTHER.get(both(kit.short(p.pn))) or next((f for k, f in MADE if re.search(k, p.made)), None) or FINISH[p.mat]


PLAIN = re.compile(r'\b(pin|washer|shim|bush|bushing|spacer|sleeve|collar|key|clip|circlip|ring|seal|o-ring|gasket|nut|stud|grommet|spring|cap|plug|dowel|lead|cable|wire|hose|pipe|loom|screw|bolt|rod|tab|keeper|clamp|gland|lid|bearing|magnet|switch|sensor|ferrule|collet)s?\b', re.I)


def maker(pn, p):
    """Astra shapes whatever has to follow a picture; a script makes turned, flat, bought and laid-in things under half a metre."""
    if not pn.startswith(PREFIX): return 'hardware'
    if pn[3:].split('-')[0] in whole.SEALED or p.ready: return 'script, sealed'
    if both(pn) in {i for r in RUN.values() for i in r}: return 'Astra'
    return 'script' if p.carry in ('pocket', 'hand') and PLAIN.search(p.name) or kit.laid(p) else 'Astra'


def rows(): return copies.rows(finish, lambda pn: 'no run yet')


def groups():
    got = {k: {r['part_id'] for r in csv.DictReader(open(os.path.join(ROOT, f'models/{k}/parts.csv'), encoding='utf-8'))} for k in ('chest', 'boosters')}
    seen = {}
    for n, p in PIECES:
        for pn in kit.names(p):
            m = maker(pn, p); r = seen.setdefault(pn, dict(part_no=pn, name=kit.called(p, pn), unit=n.replace('_short', ''), pieces=0, maker=m, run=next((k for k, v in RUN.items() if both(pn) in v), ''), finish=finish(p)[1], carry=p.carry,
                                                          size_mm='x'.join('%.0f' % (1000*v) for v in p.size), made_already='chest' if m == 'hardware' and pn in got['chest'] else 'boosters' if m == 'hardware' and pn in got['boosters'] else ''))
            r['pieces'] += len(p.placed)//len(kit.names(p))*UNITS[n]
    with open(os.path.join(ROOT, 'design/arms/model-briefs/groups.csv'), 'w', newline='', encoding='utf-8') as f:
        w = csv.DictWriter(f, list(next(iter(seen.values()))), lineterminator='\n'); w.writeheader(); w.writerows(sorted(seen.values(), key=lambda r: (whole.SOURCES.index(r['unit']), r['part_no'])))
    print(len(seen), 'numbers,', sum(r['pieces'] for r in seen.values()), 'pieces')
    for u in whole.SOURCES: L = [r for r in seen.values() if r['unit'] == u]; print(u, *('%s %d/%d' % (k, sum(r['maker'] == k for r in L), sum(r['pieces'] for r in L if r['maker'] == k)) for k in ('Astra', 'script', 'script, sealed', 'hardware')), sep=' | ')
    print('hardware still to make:', *sorted(r['part_no'] for r in seen.values() if r['maker'] == 'hardware' and not r['made_already']))


if __name__ == '__main__': groups() if sys.argv[1:] == ['groups'] else copies.main(sys.modules[__name__])
