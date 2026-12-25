extends "res://tests/foot_rig_refusals_test.gd"
## The end of the cycle foot_rig_refusals_test starts, judged the same way: the
## right leg turned over before it leaves the rig, then its dock.

func run() -> void:
	if not await start("right_leg_dock"):finish("FOOT_RIG_REFUSALS_RIGHT_DOCK");return
	walk("right_leg_dock","right_leg_dock",["right_leg_dock"])
	verdict("FOOT_RIG_REFUSALS_RIGHT_DOCK")
