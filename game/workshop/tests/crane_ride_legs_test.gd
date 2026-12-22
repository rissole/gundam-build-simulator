extends "res://tests/kit/crane_ride_check.gd"
## The left leg's three members, judged and ridden in their own stage (crane
## ride clearance, 2026-12-22: the seated shin and fork platforms stood on the
## leg rig's walkways). Their ends are checked with the foot on the leg rig,
## then each member is ridden end to end from its rack to its seat, the empty
## hook along the transfer lane, and bolted and braced as the leg build does.

## The transfer lane's z: empty hooks change lane there in front of the gantry.
const LANE_Z := 13.0

func run() -> void:
	if not await start("left_leg_build"):finish_as("CRANE_RIDE_LEGS");return
	bind()
	ends_clear(["shin","fork","spar"],"left_leg_build")
	expect(command(carrier,"advance"),"the foot rig runs the left foot to the seat")
	for task in ["shin","fork","spar"]:
		if not await ride_route(task,LANE_Z) or not secure_member("left_leg",task):break
		# Leg S03 and foot T05: the tailstock takes the pallet, the foot rig goes home.
		if task=="shin" and not (tail_stroke("in") and command(carrier,"return")):break
	finish_as("CRANE_RIDE_LEGS")
