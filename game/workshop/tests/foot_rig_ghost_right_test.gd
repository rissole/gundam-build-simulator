extends "res://tests/foot_rig_ghost_test.gd"
## The right leg's foot rig rows, from the crane taking the empty pallet off.

func plan() -> Dictionary:
	return {"from":"right_leg_build","stages":["right_leg_build"],
		"steps":[["right_leg","Dock the prepared foot"],["right_leg","Clamp the foot"]],
		"after":"right_leg / Dock the prepared foot / turn:seat -> service_crane"}
