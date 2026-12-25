"""The default order of the whole backpack, read by whole.py: (sub-assembly, its pages or None for the rest), or a step on the rig or robot: (title, control, where, seconds).

The numbered steps are those of ../direction.md. Everything marked bench can be done earlier.
"""
ORDER = [
    ("pump", None), ("chamber", None), ("thrust", None), ("bell", None), ("band", ("d1", "d2", "d3", "d4", "d5")),
    ("arms", ("box", "boxscrews", "corners", "cheeks", "hinge", "cups", "upright", "hook", "caps", "shut")),
    ("spine", ("first", "shut", "webs", "tubes", "ribs", "front", "sides", "upper", "ties", "bushes", "hooks", "back", "chin")),
    ("arms", None), ("swivel", None), ("gears", ("case", "wheel", "middle", "worm", "bridge", "ends", "side", "couple", "dial", "hood")), ("beam", None),
    ("lines", ("blocks", "carrier", "wings", "loom", "wind", "ends", "lead")), ("spine", None), ("gears", None), ("neck", ("clamps", "neck")), ("fins", None), ("brow", ("brow", "catch")),
    ("1 Bells to the robot", "crane ride", "robot", 150), ("2 Lay both engines in the frame", "carry, both hands", "rig", 60), ("3 Caps over the axles", "swing nuts", "rig", 45), ("band", None),
    ("shells", ("r1", "r2", "r3", "a1", "r4", "a2", "a3", "am", "a4", "b1", "r5", "b2")), ("4 Lift the beam, wheel the engines apart", "hand wheel", "rig", 45), ("4 Lower armour on: two quarters, then the back", "carry", "rig", 90), ("4 Its latches", "latch runner", "rig", 40), ("4 Wheel shut, drop the beam", "hand wheel", "rig", 40),
    ("5 Frame and engines to the robot", "crane ride", "robot", 180), ("6 Turn both bells home", "roll the rim", "robot", 60), ("7 Lift the beam", "heave", "robot", 15), ("8 Wheel the engines apart", "hand wheel", "robot", 30),
    ("9 Bolt the frame to the chest", "eight big bolts", "robot", 90), ("lines", ("home",)), ("10 Two fins", "carry", "robot", 40), ("neck", None), ("brow", None),
    ("topframe", ("t1", "t2", "t3", "t4", "t5", "t6", "t7", "t8", "t9", "t10", "t11", "t12", "t13", "t14")), ("fan", None), ("11 Fans in", "hoist and slide home", "rig", 80), ("topframe", None),
    ("shells", None), ("11 Top armour on", "carry", "rig", 60), ("11 Its latches", "latch runner", "rig", 40), ("nose", None), ("12 Noses on", "eight bolts", "rig", 80),
    ("13 A top to the robot (right, then left)", "crane ride", "robot", 300), ("14 Snap its band shut", "two-handed handle", "robot", 20), ("lines", None), ("16 Wheel both boosters shut", "hand wheel", "robot", 30), ("17 Drop the beam", "heave", "robot", 10)]
# Pairs of part numbers in different sub-assemblies that are meant to overlap, with why.
JOINS = {("BP-216", "BP-558"): "the two halves of the self-sealing fuel plug push each other open"}
