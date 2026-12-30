"""An arm part as numbers, for whoever writes its shape: python3 models/arms/src/facts.py RUN [252 255]
The boosters' facts (models/boosters/src/facts.py) on the arm's design: solids, holes and who sits in them, what touches each side and how far the side is free, millimetres, arm axes (Z = -t).
"""
import importlib.util, os, sys
sys.dont_write_bytecode = True; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import design                              # this folder's, before the boosters' page asks for one
spec = importlib.util.spec_from_file_location('booster_facts', os.path.join(HERE, '../../boosters/src/facts.py')); it = importlib.util.module_from_spec(spec); spec.loader.exec_module(it); it.PARTS = design.DESIGN
if __name__ == '__main__':
    run = sys.argv[1]; around = design.near(run)
    for pn in ['AR-'+k.removeprefix('AR-') for k in sys.argv[2:]] or design.RUN[run]: print('\n'.join(it.facts(pn, around)))
