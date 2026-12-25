extends "res://tests/foot_rig_refusals_test.gd"
## The rest of the cycle foot_rig_refusals_test starts, judged the same way: from
## the built left leg through its dock, the whole right leg and its dock, with the
## right leg turned over before it leaves the rig.

func run() -> void:
	if not await start("left_leg_dock"):finish("FOOT_RIG_REFUSALS_DOCK");return
	walk("left_leg_dock","right_leg_dock",["right_leg_dock"])
	verdict("FOOT_RIG_REFUSALS_DOCK")
