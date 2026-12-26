"""The calf engine's models: the chest's tool (models/chest/src/chest.py, whose first page says how it is used) on the engine's design (design.py beside this).

    import sys; sys.path.insert(0, 'models/leg-engine/src')
    from leg_engine import *
    r = Run('engine_fire'); o = r['LG-621']; ...; r.finish()
Places are in engine axes: X to the leg's inner side, Y up the leg, Z out of the bell.

  blender --background --factory-startup --python models/leg-engine/src/leg_engine.py -- start RUN      the starting sheet
  blender --background --factory-startup --python models/leg-engine/src/leg_engine.py -- blocks RUN     the block-outs through every check but the one for bare flats; writes nothing
"""
import os, sys
sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, '../../chest/src')]
import design                              # this folder's, before the tool asks for one
from chest import *
import chest

if __name__ == '__main__': chest.command()
