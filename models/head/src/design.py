"""The head's design as data for modelling: which pieces a run holds, their solids and holes, places and neighbours. The chest's tool, models/chest/src/chest.py, asks it for all of these.

Read from design/head/parts every time, so a changed size there reaches the models. Pure Python; Blender is not needed.

    python3 models/head/src/design.py          writes models/head/parts.csv, prints one line a run
    python3 models/head/src/design.py RUN      the run's table for its brief
Robot axes in metres: X out to the robot's right, Y forward, Z up from the soles.
"""
import copy, csv, os, re, sys
sys.dont_write_bytecode = True
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '../../..'))
DESIGN = os.path.join(ROOT, 'design/head/parts')
sys.path[:0] = [DESIGN, os.path.join(ROOT, 'models/tools')]
import kit
import solids as _read; _read.FLATS = True          # a hexagon is as wide as its flats
from solids import solid, solids                    # before any part of the head: it marks the kit's shapes as they are drawn
import bowl, crest, face, guards, latch, bridge, camera, stand, frame, top, wiring
import copies, models

# What is modelled in one go: name of the .blend, what is in it, its numbers.
RUNS = [
    ('head_guards', 'Three guards a side, the middle one\'s stud', '101 102 103 121'),
    ('head_bowl', 'The bowl: five folded plates, roof and its lids', '201 202 203 204 205 206 207'),
    ('head_rings', 'What guards and bowl lie on: three hoops, two rings.', '111 112 113 211 212'),
    ('head_brow', 'The brow and its red marker', '221 222'),
    ('head_crest', 'The crest: core, two skins, yoke, nut, and the stud it sits on', '401 402 403 412 413 231'),
    ('head_face', 'The faceplate with its eyelids, light guides, forks, pins and pull strap', '301 302 303 304 305 306'),
    ('head_mask', 'The mask, its cheek plates and their standoffs, forks and pins', '311 312 313 314 315'),
    ('head_inside', 'Faceplate hinge, seat and release fittings', '541 561 564 565 567'),
    ('head_camera', 'Turning camera, front glass, light and its steel surround', '631 632 648 649 653 655 658'),
    ('head_stand', 'Workshop stand from the floor plate to the locating key', '901 902 903 904 905 906 907'),
    ('head_bridge', 'Bridge plate, mounting pads, handles and wings', '701 702 703 704 705 714'),
    ('head_frame', 'Hub, baseplate and cable ring', '501 502 503'),
    ('head_top', 'Lifting beam cheeks, blocks and quarter-turn seats', '575 576 577'),
    ('head_latch', 'Mask hold-open hook, pivot and stop', '548 569 547'),
    ('head_wiring', 'Neck plug coupling, grip and boot', '739 741 732'),
]
SUBS_ = {m.SUB.name: copy.copy(m.SUB) for m in (guards, bowl, face, crest, latch, bridge, camera, stand, frame, top, wiring)}
PAIRS = {r['part_no'][:-2] for n in SUBS_ for r in csv.DictReader(open(os.path.join(DESIGN, n+'.csv'), encoding='utf-8')) if re.fullmatch(r'HD-\d+-[RL]', r['part_no'] or '')}
copies.use(SUBS_, RUNS, 'HD-', 'models/head', PAIRS)
from copies import FOLDER, ORDER, WHERE, PIECES, PLACED, PREFIX, RUN, SUBS, both, budget, count, first, of, soft


def stud_place(a, q):
    """Match the centre and
    axis of the head cylinder exactly and keep the slot level."""

    def frame(copy):
        _, centre, direction, *_ = solid(copy.piece.add[0])
        origin = copy.put(centre)
        axis = models.sub(copy.put(models.add(centre, direction)), origin)
        return models.tr(kit._basis(axis)), origin

    return *models.after(frame(q), models.inv(frame(a))), False, True


def place(a, q):
    if a.key.split('@')[0] == 'HD-121':
        return stud_place(a, q)
    return copies.place(a, q)


LISTED = {id(q): i for i, (_, q) in enumerate(PLACED)}          # which of two pieces on one page goes on first: the order of the design's list
ROOM = 1.6                                                      # a round part may have this many times its plain solid's triangles
# The most triangles for one: the robot's face to the world gets forged depth.
copies.FORGED.update({'HD-101': 9000, 'HD-102': 8000, 'HD-103': 9000, 'HD-111': 1600, 'HD-112': 1600, 'HD-113': 1600, 'HD-121': 500,
                      'HD-201': 3800, 'HD-202': 3800, 'HD-203': 3800, 'HD-204': 3800, 'HD-205': 5600, 'HD-206': 4400, 'HD-207': 500, 'HD-211': 2400, 'HD-212': 1800,
                      'HD-221': 12000, 'HD-222': 120, 'HD-401': 2600, 'HD-402': 3600, 'HD-403': 3000, 'HD-412': 5000, 'HD-413': 2400, 'HD-231': 4000,
                      'HD-301': 8000, 'HD-302': 3000, 'HD-303': 500, 'HD-304': 1200, 'HD-305': 300, 'HD-306': 1800,
                      'HD-311': 14000, 'HD-312': 3000, 'HD-313': 4400, 'HD-314': 240, 'HD-315': 500})
_all, _t = (-9, 9), .0006
def _box(x=_all, y=_all, z=_all): return tuple(zip(*(v if isinstance(v, tuple) else (v-_t, v+_t) for v in (x, y, z))))
TIGHT = {}                                                      # number -> metres it may stand out past the drawing, for parts that slide or turn past others
SQUARE = {}                                                     # number -> boxes whose edges a brief keeps square
SQUARE_LEFT = {None: .35}                                       # how much of the outer edge may stay square
LOOSE = {'HD-111', 'HD-112', 'HD-113', 'HD-211', 'HD-212', 'HD-401', 'HD-412', 'HD-231', 'HD-302', 'HD-312', 'HD-303', 'HD-315', 'HD-306'}          # lies or hangs alone before a neighbour covers its edges
GROOVED = {}                                                    # what a brief cuts out of a seat
RELIEVED, KEPT, ENDED, STEPPED = {'HD-231': {'HD-413'}}, {}, {}, {}                 # as in models/arms/src/shape.py, for the head's numbers
ENDED['HD-221'] = {'+X': .0025, '-X': .0025}                     # 3: the foot's bevel of 18 under a leaning side takes 2.2 off the brow's widest line
STEPPED['HD-221'] = [((.92, -9, 16.47), (.94, 9, 16.60), .0025), ((-.94, -9, 16.47), (-.92, 9, 16.60), .0025)]

# The guard feet slope inwards. At the 45 degree break the widest
# line retreats by bevel * slope / (1 + slope). At the free end the
# front bevel also trims the tip of the return. See guard_faults.py.
ENDED['HD-101'] = {'+X': .0018, '-Y': .0016}
ENDED['HD-102'] = {'-Y': .0024, '+Y': .0020}
ENDED['HD-103'] = {'+Y': .0021}
STEPPED['HD-101'] = [((1.045,-.582,16.499),(1.061,.456,16.515),.0018),
                     ((0,-1.111,16.499),(.601,-1.095,16.515),.0016)]
STEPPED['HD-102'] = [((0,-1.126,16.099),(.625,-1.110,16.115),.0024)]


def near(run, only=None):
    """Whatever may touch a run's parts."""
    mine = [q for pn in only or RUN[run] for _, q in of(pn)]; lo = [min(min(q.lo[i], q.hi[i]) for q in mine)-.06 for i in range(3)]; hi = [max(max(q.lo[i], q.hi[i]) for q in mine)+.06 for i in range(3)]
    return [(n, q) for n, q in PLACED if all(min(q.lo[i], q.hi[i]) < hi[i] and max(q.lo[i], q.hi[i]) > lo[i] for i in range(3))]


FINISH = {'dark': ('dark steel', 'K.Frame'), 'frame': ('dark steel', 'K.Frame'), 'steel': ('machined steel', 'K.Steel'), 'ochre': ('ochre', 'K.Ochre'), 'yellow': ('ochre', 'K.Ochre'), 'ivory': ('off-white', 'K.Ivory'), 'red': ('red', 'K.Red'), 'rubber': ('black rubber', 'K.Rubber'), 'glass': ('blue glass', 'K.BlueGlass')}
FINISH.update({'brass': ('bronze', 'K.Bronze'), 'copper': ('copper', 'K.Copper'), 'green': ('motor green', 'K.MotorGreen')})
OTHER = {'HD-653': ('amber light', 'K.CoreGlow'), 'HD-306': ('amber light', 'K.CoreGlow')}                # the slits of the eyes: the one finish that gives off light
def finish(p): return FINISH['steel'] if re.match('[CHLN]-', p.pn) else OTHER.get(both(p.pn).split('@')[0]) or FINISH[p.mat]          # a screw or nut is bare steel, as on the rest of the robot
def rows(): return copies.rows(finish, lambda pn: 'no run yet')


if __name__ == '__main__': copies.main(sys.modules[__name__])
