"""Robot datums that several generators share, in metres.

Source: design/torso/upper-body-interfaces.md. After a change here, rerun
author_workshop_blockout.py, then author_leg_prototype.py.
"""

# Shoulder ball centre, either side of the robot's centreline (|X|).
SHOULDER_X = 2.45

# Where the later loads sit on the built chest, from its seat on the waist (up, back).
# Backpack hinge line: behind the back plates (1.50), clear of the backpack frame's pads.
HINGE_Y, HINGE_Z = 2.80, 1.54
# Head: 1 cm over the collar's top. Its feet are too wide for the collar's opening.
HEAD_Y = 4.33
