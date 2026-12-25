extends "res://tests/kit/crane_ride_check.gd"
## Fetching the right arm from its store (chest page "Bring the right arm onto
## the arm rig"), ridden end to end in its own stage: the crane console is the
## only way to it. The deck hung outside the east wall there, so the ride was
## always refused at the wall (2026-12-26).

## Along the hall beside the gantry and across behind the Foot cradle, whose
## clamp beams stand tipped up by then, as the crane's own planned trip goes.
const LANE_Z := -5.5
const CARRY_Y := 4.8

func run() -> void:
	if not await start("right_arm"):finish_as("CRANE_RIDE_ARM_STORE");return
	bind()
	ends_clear(["right_arm_store","right_arm"],"right_arm")
	await ride_route("right_arm_store",LANE_Z,Vector3.ZERO,CARRY_Y)
	finish_as("CRANE_RIDE_ARM_STORE")
