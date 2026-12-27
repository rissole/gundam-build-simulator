"""The tall boosters' design as data for modelling: which pieces a run holds, their solids and holes, places and neighbours. The chest's tool, models/chest/src/chest.py, asks it for all of these.

Read from design/torso/backpack/parts (the kit) every time, so a changed size there reaches the models. Pure Python; Blender is not needed.

    python3 models/boosters/src/design.py          writes models/boosters/parts.csv, prints one line a run and what one backpack comes to in triangles
    python3 models/boosters/src/design.py RUN      the run's table for its brief
A run is modelled in the axes of its sub-assembly: Booster axes (P, Q, A as X, Y, Z) for what swings, robot axes for the hinge frame.
"""
import csv, math, os, re, sys
sys.dont_write_bytecode = True
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '../../..'))
sys.path[:0] = [os.path.join(ROOT, 'design/torso/backpack/parts'), os.path.join(ROOT, 'models/tools')]
import kit
from solids import solid, solids          # before any sub-assembly: it marks the kit's shapes as they are drawn
import copies, models, whole

# What is modelled in one go: name of the .blend, what is in it, its numbers. A right and a left are one drawing. Runs ending in _simple need no modeller: made.py makes them.
RUNS = [
    ('boosters_thrust_forged', 'Side plates and cross beams of the thrust frame', '202 208 209'),
    ('boosters_thrust_frame', 'Axles, joint flange, air way, plugs', '201 203 206 210 223 224 222 215 216 219 207'),
    ('boosters_barrel_a', 'Base plate, pump brackets, armour arcs, window covers, elbow, socket blocks', '212 214 238 237 220 233'),
    ('boosters_barrel_b', 'Barrel, armour posts, quarter-turn studs, clips, flange screws', '231 236 240 226 241 228'),
    ('boosters_cross_a', 'The lower cross piece: its four long plates', '322 326 327 321'),
    ('boosters_cross_b', 'The lower cross piece: eyes and diaphragms, the floor, cleats, power tubes, shaft seats', '324 323 328 330 331 332'),
    ('boosters_spine_a', 'The spine box: webs, side plates, front plate', '329 339 333'),
    ('boosters_spine_b', 'The spine box: folded corners, shelves, ribs, shaft seat, rod cups', '335 340 336 338 334 337'),
    ('boosters_upper_a', 'The upper cross beam: its two long plates, flanges, diaphragms', '341 347 342 343 344'),
    ('boosters_upper_b', 'The upper cross beam: eyes and their bushes, the four hooks on the chest, gussets, back plates, fillers', '346 325 349 348 351 352 354'),
    ('boosters_upper_c', 'What closes the spine: top front plate, chin, roof and its lid, rear cover, wheel plate', '356 355 357 358 361 362'),
    ('boosters_shells_a', 'Lower armour, the upper row: side, corner and front panels, the slotted back, its tray', '650 650-F 651 652 653 664'),
    ('boosters_shells_b', 'Lower armour, the bottom row and the two lips', '654 655 656 656-F 647 647-F'),
    ('boosters_shells_c', 'Top armour, the front: side panel, foot, creased corners, front', '657 658 659 660 661'),
    ('boosters_shells_d', 'Top armour, the back, and the ribs of the tops', '662 663 643 644 645 646'),
    ('boosters_shells_e', 'Ribs and middle strips of the lower armour', '641 642 641-F 642-F 652-G 652-T'),
    ('boosters_nose_a', 'Floor, cage and the three hoops of the turning air duct', '591 599 596 601 602 603'),
    ('boosters_nose_b', 'Grille frame, intake vanes, rear louvres and the cheek', '605 606 607 611 624 625 626'),
    ('boosters_nose_c', 'Side skins, crown skins and lid', '617 618 620 621 622 623'),
    ('boosters_frame_simple', 'Tie rods, wedges, shoulder screws, lid pivot and studs of the frame', '345 350 353 359 360'),
    ('boosters_thrust_simple', 'Key, rings, spring, seals, pins and every lead of the thrust frame', '204 205 217 218 230 232 239 225 227 221 229 234 235'),
]
GROUPS = {r['part_no']: r for r in csv.DictReader(open(os.path.join(ROOT, 'design/torso/backpack/model-briefs/groups.csv'), encoding='utf-8'))}      # written by the design's models.py
copies.use(whole.subs(), RUNS, 'BP-', 'models/boosters', {k[:-2] for k, r in GROUPS.items() if r['left_right'] == 'right'})
copies.FORGED.update({'BP-202': 5800, 'BP-208': 4600, 'BP-209': 5600, 'BP-212': 6900, 'BP-231': 9800, 'BP-237': 1500, 'BP-226': 320, 'BP-322': 6000, 'BP-326': 6000, 'BP-327': 3900, 'BP-329': 5000, 'BP-339': 3000, 'BP-333': 3200, 'BP-336': 1700, 'BP-338': 2000, 'BP-334': 1500, 'BP-337': 1100, 'BP-341': 6000, 'BP-347': 6000})      # about 2.3 times the plain solid, 6,000 at most: every rib's foot and top edge is drawn
ROOM = 1.6                 # a round part may have this many times its plain solid's triangles: a third more left a bearing seat no room for its scallops
from copies import FOLDER, ORDER, WHERE, PIECES, PLACED, PREFIX, RUN, SUBS, both, budget, count, first, of, place, soft


def near(run, only=None):
    """Whatever may touch a run's parts, in that run's axes. Boosters: the right one's surroundings, and of the left one's what stands differently there, since both engines are made of the same pieces."""
    pns = only or RUN[run]; mine = [q for pn in pns for _, q in of(pn)]; own = {of(pn)[0][0] for pn in pns}; kinds = {whole.AXES.get(n) for n in own}
    if len(kinds) != 1: raise SystemExit(f'{run}: its parts are drawn in several axes: {kinds}')
    kind = kinds.pop(); lo = [min(q.lo[i] for q in mine)-.06 for i in range(3)]; hi = [max(q.hi[i] for q in mine)+.06 for i in range(3)]; out = []
    for n, q in PLACED:
        k = whole.AXES.get(n)
        if kind == k: put = [q]+([whole.in_place(n, q, -1).moved(models.inv(kit.BOOSTER[-1]))] if k and (n in ('swivel', 'fins') or n == 'chamber' and q.piece.page in ('c1', 'c2')) else [])
        elif kind: back = {s: models.inv(kit.BOOSTER[s] if kind == 'booster' else models.after(kit.BOOSTER[s], kit.BELL[s])) for s in (1, -1)}; put = [whole.in_place(n, q, s).moved(back[s]) for s in (1, -1)]
        else: put = [whole.in_place(n, q, s) for s in (1, -1)]
        out += [(n, g) for g in put if all(g.lo[i] < hi[i] and g.hi[i] > lo[i] for i in range(3)) and not (n not in own and kit.laid(g.piece) and clear(g, mine))]
    return out


def clear(cable, mine):
    """Is another sub-assembly's cable nowhere within 30 mm of the run's parts? The coiled power line's box reaches round half an engine, and asking its 140 turns about every point took most of a check."""
    P = set()
    for f in (f[1] if f[0] == 'soft' else f for a in cable.piece.add for f in a.faces):
        for a, b in zip(f, f[1:]+f[:1]): k = max(1, round(math.dist(a, b)/.015)); P |= {tuple(round(u+(v-u)*i/k, 2) for u, v in zip(a, b)) for i in range(k)}      # every 10 mm is enough
    P = [cable.put(p) for p in P]
    return not any(max(q.lo[i]-p[i] for i in range(3)) < .03 and max(p[i]-q.hi[i] for i in range(3)) < .03 and q.depth(p) > -.03 for q in mine for p in P)


# The design colours its parts to tell them apart in pictures. What they wear follows the approved look: gunmetal structure, machined faces, ochre for what a hand works. Bright yellow belongs to the workshop's machines.
FINISH = {'frame': ('dark steel', 'K.Frame'), 'dark': ('dark steel', 'K.Frame'), 'steel': ('machined steel', 'K.Steel'), 'yellow': ('ochre', 'K.Ochre'), 'ochre': ('ochre', 'K.Ochre'),
          'ivory': ('off-white', 'K.Ivory'), 'cockpit': ('cockpit grey', 'K.Grey'), 'rubber': ('black rubber', 'K.Rubber'), 'copper': ('copper', 'K.Copper'), 'brass': ('bronze', 'K.Bronze'),
          'glass': ('blue glass', 'K.BlueGlass'), 'green': ('motor green', 'K.MotorGreen'), 'red': ('red', 'K.Red')}
MADE = [('rubber', ('black rubber', 'K.Rubber')), ('harden|chrom|polish|spring|nickel', ('bright steel', 'K.Chrome')), ('stainless', ('machined steel', 'K.Steel'))]      # what it is made of goes before its colour
OTHER = {'BP-210': ('machined steel', 'K.Steel'), 'BP-222': ('dark steel', 'K.Frame'), 'BP-241': ('ochre', 'K.Ochre')}      # the bright air way; a sealed connector; the clip a hand hooks on


def finish(p):
    if re.match('[HLN]-', p.pn): return 'machined steel', 'K.Steel'          # a screw or nut is no handle: bare steel, as on the foot and the core
    return OTHER.get(both(kit.short(p.pn))) or next((f for k, f in MADE if re.search(k, p.made)), None) or FINISH[p.mat]


def rows():
    group = {both(k): r['group'] for k, r in GROUPS.items()}; return copies.rows(finish, lambda pn: f'group {group[pn]}')


if __name__ == '__main__': copies.main(sys.modules[__name__])
