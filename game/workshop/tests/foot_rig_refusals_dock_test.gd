extends "res://tests/foot_rig_refusals_test.gd"
## The cycle foot_rig_refusals_test starts, judged the same way: the built left
## leg through its dock and the whole right leg, up to its own dock
## (foot_rig_refusals_right_dock_test).

func run() -> void:
	if not await start("left_leg_dock"):finish("FOOT_RIG_REFUSALS_DOCK");return
	walk("left_leg_dock","hip_cylinders_b")
	verdict("FOOT_RIG_REFUSALS_DOCK",false)
