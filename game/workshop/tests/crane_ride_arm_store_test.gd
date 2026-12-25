extends "res://tests/kit/crane_ride_check.gd"
## Fetching the right arm from its store (chest page "Bring the right arm onto
## the arm rig"), ridden end to end in its own stage: the crane console is the
## only way to it. The deck hung outside the east wall there, so the ride was
## always refused at the wall (2026-12-26).

## Along the hall beside the gantry and across behind the Foot cradle, at the
## height held C then carries the arm down the bay.
const LANE_Z := -5.5
const CARRY_Y := 7.0

## Flown straight at the leg rig's foot clamp, the empty hook is told to rise over it.
func straight_flight() -> void:
	ride._bring("right_arm_store")
	ride.hook=Vector3(14.1,6.15,12.5)
	crane._refresh()
	for i in 200:
		ride.drive(Vector3(0,0,-1),.05)
		if not ride.blocked_reason.is_empty():break
	expect(ride.blocked_reason=="Raise the crane over the foot clamp.","flown into the foot clamp, the refusal says to rise: "+ride.blocked_reason+" at "+str(ride.hook))
	ride.end_flight();crane._refresh()

func run() -> void:
	if not await start("right_arm"):finish_as("CRANE_RIDE_ARM_STORE");return
	bind()
	ends_clear(["right_arm_store","right_arm"],"right_arm")
	ways_clear(["right_arm_store"],"right_arm")
	straight_flight()
	await ride_route("right_arm_store",LANE_Z,Vector3.ZERO,CARRY_Y)
	finish_as("CRANE_RIDE_ARM_STORE")
