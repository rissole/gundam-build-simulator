"""The calf engine's design as data for modelling: which pieces a run holds, their solids and holes, places and neighbours. The chest's tool, models/chest/src/chest.py, asks it for all of these.

Read from design/legs/engine/engine.py every time, so a changed size there reaches the models. Pure Python; Blender is not needed.

    python3 models/leg-engine/src/design.py        writes models/leg-engine/parts.csv, prints one line a run and what a leg's two engines come to in triangles
    python3 models/leg-engine/src/design.py RUN    the run's table for its brief
Engine axes: X = s, to the leg's inner side; Y = t, up the leg; Z = w, out of the bell.
"""
import os, re, sys
sys.dont_write_bytecode = True
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '../../..'))
sys.path[:0] = [os.path.join(ROOT, 'design/legs/engine'), os.path.join(ROOT, 'models/tools')]
import kit
from solids import solid, solids          # before the engine: it marks the kit's shapes as they are drawn
import copies, engine

RUNS = [
    ('engine_shell', 'The outside, cut from the accepted meshes, and what lies in the bell wall', '601 628 629 639 642 644 643 454'),
    ('engine_fire', 'What burns: injector, plug, throat', '621 604 627 605 623 602 625 620 624 606 603'),
    ('engine_head', 'What moves: crank, valves, motor, igniters', '609 616 607 608 610 614 611 612 613 615 617 618 619 630 632 633 634 641 635 638 640'),
    ('engine_simple', 'Plain rings: a script makes them (simple.py), no modeller', '622 626 631 645'),
]
copies.use({'engine': engine.SUB, 'bell': engine.BELL}, RUNS, 'LG-', 'models/leg-engine')
from copies import FOLDER, ORDER, WHERE, PIECES, PLACED, PREFIX, RUN, SUBS, both, count, first, of, place


def near(run, only=None): return PLACED                  # both sub-assemblies are drawn in the engine's axes


STEEL, FRAME, CHROME, OCHRE = ('machined steel', 'K.Steel'), ('dark steel', 'K.Frame'), ('bright steel', 'K.Chrome'), ('ochre', 'K.Ochre')
FINISH = {'frame': FRAME, 'dark': FRAME, 'steel': STEEL, 'yellow': OCHRE, 'ochre': OCHRE, 'ivory': ('off-white', 'K.Ivory'), 'cockpit': ('cockpit grey', 'K.Grey'), 'rubber': ('black rubber', 'K.Rubber'),
          'copper': ('copper', 'K.Copper'), 'brass': ('bronze', 'K.Bronze'), 'glass': ('blue glass', 'K.BlueGlass'), 'green': ('motor green', 'K.MotorGreen'), 'red': ('red', 'K.Red')}
# Where the design's page on its models (design/legs/engine/model-briefs/README.md) names another finish than the drawing's colour, and its triangles for what is seen on the finished leg. The rest is shut in and takes less.
OTHER = {'LG-642': ('bronze', 'K.Bronze'), 'LG-603': ('bronze', 'K.Bronze'), 'LG-606': ('bronze', 'K.Bronze'), 'LG-618': ('bronze', 'K.Bronze'), 'LG-605': ('copper', 'K.Copper'), 'LG-607': CHROME, 'LG-611': CHROME, 'LG-624': STEEL, 'LG-635': ('black rubber', 'K.Rubber'),
         'LG-616': FRAME, 'LG-627': ('black rubber', 'K.Rubber'), 'LG-625': ('black rubber', 'K.Rubber')}      # the last two are carbon: dark and matt
SEEN = {'LG-601': 9000, 'LG-628': 8000, 'LG-629': 2200, 'LG-639': 7000, 'LG-642': 5000, 'LG-644': 5000, 'LG-454': 2400, 'LG-621': 6000, 'LG-605': 2400, 'LG-602': 2400, 'LG-625': 700, 'LG-609': 1400, 'LG-616': 1800, 'LG-608': 1300, 'LG-610': 1000, 'LG-614': 500, 'LG-612': 1300, 'LG-613': 500, 'LG-630': 1600, 'LG-633': 700, 'LG-632': 450, 'LG-623': 4000, 'LG-624': 900, 'LG-627': 3000, 'LG-603': 600, 'LG-615': 2700, 'LG-618': 800, 'LG-640': 1200, 'LG-622': 1100, 'LG-626': 1300, 'LG-631': 1200, 'LG-645': 1500}


def soft(p): return copies.soft(p) or kit.short(p.pn) in ('LG-620', 'LG-631')      # no chipped paint on the plug's spring and the belt wire: every facet of a wire of 8 sides counts as an edge, and it came out black all over
def finish(p): return OTHER.get(kit.short(p.pn)) or FINISH[p.mat]
def budget(p): return SEEN.get(kit.short(p.pn)) or copies.budget(p, {'crane': 2400, 'two-hand': 1800, 'trolley': 1800, 'hand': 800, 'pocket': 300})
def rows(): return copies.rows(finish, lambda pn: 'no run yet')


if __name__ == '__main__': copies.main(sys.modules[__name__])
