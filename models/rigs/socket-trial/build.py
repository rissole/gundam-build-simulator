"""The shoulder's wooden test ball. Metres, centre of the ball at the origin."""
import sys
from math import cos, sin, pi
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.dont_write_bytecode = True
spec = spec_from_file_location("kit", HERE.parents[1]/"rig-kit/build.py")
kit = module_from_spec(spec)
spec.loader.exec_module(kit)
kit.OUT = HERE/"output"
kit.PALETTE["wood"] = ("c49662", 0, .62, 0)
kit.reset()
p = kit.Part()
p.lathe("wood", (0,0,0), (0,1,0), [(-.34*cos(i*pi/40), max(.015,.34*sin(i*pi/40))) for i in range(41)], 56)
p.rod("steel", (0,-.337,0), (0,.609,0), .015, 24)
# Recess the lower plate to stay inside the spherical running surface.
p.rod("steel", (0,-.339,0), (0,-.325,0), .049, 32)
p.rod("steel", (0,.335,0), (0,.343,0), .046, 32)
p.rod("graphite", (0,.387,0), (0,.555,0), .021, 24)
p.ring_solid("yellow", (0,.657,0), (0,0,1), [(-.013,.066),(.013,.066)], .041, 36)
kit.obj("TestBall", p)
kit.export("socket_ball")
