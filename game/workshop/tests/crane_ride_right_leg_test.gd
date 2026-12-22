extends "res://tests/kit/crane_ride_check.gd"
## The right leg's trips judged in their own stage (crane ride clearance,
## 2026-12-22): the empty pallet, the right foot and the three members are
## checked at their ends where the left leg's members have left the racks.
## The empty pallet and the right foot go by the stage's console runner, then
## the right shin, whose platform moved off the right walkway, is ridden end
## to end. The right fork and spar keep their platforms; the left fork now
## hangs its platform as the right one does and is ridden by
## crane_ride_legs_test.

const LANE_Z := 13.0

func run() -> void:
	if not await start("right_leg_build"):finish_as("CRANE_RIDE_RIGHT_LEG");return
	bind()
	ends_clear(["empty_pallet","right_foot","right_shin","right_fork","right_spar"],"right_leg_build")
	var error: String=""
	for task in ["empty_pallet","right_foot"]:
		if error.is_empty():error=stages._transfer(task)
		if error.is_empty():error=stages._park()
	expect(error.is_empty(),"the empty pallet and the right foot go by the console: "+error)
	if error.is_empty() and command(carrier,"advance"):
		if await ride_route("right_shin",LANE_Z):secure_member("right_leg","shin")
	finish_as("CRANE_RIDE_RIGHT_LEG")
