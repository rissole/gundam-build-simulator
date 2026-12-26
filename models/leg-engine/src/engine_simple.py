"""The calf engine's four plain rings, brief design/legs/engine/model-briefs/04-simple.md: the design's own solids, splits and groove included, with broken edges.

  blender --background --factory-startup --python models/leg-engine/src/engine_simple.py
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from leg_engine import *
from made import soften

EDGE = {'622': .5, '626': .4, '645': .5}      # mm; the belt wire, 631, is round already
r = Run('engine_simple'); r.bare = False       # rings 3 to 10 thick, all of them seat: the check for form can't judge them
for pn, w in EDGE.items(): soften(r[pn].data, w/1000)
r.finish(small=True)
