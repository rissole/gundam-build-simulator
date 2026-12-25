extends "res://tests/foot_rig_ghost_test.gd"
## foot_rig_ghost_test's rules through the left leg's docking, to its pallet's way home.

func plan() -> Dictionary:
	return {"from":"hip_cylinders_a","stages":["hip_cylinders_a","left_leg_dock"],
		"steps":[["left_leg","Recover the sole pallet"]],
		"after":"left_leg / Recover the sole pallet / lift:handover -> service_crane"}
