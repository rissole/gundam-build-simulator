extends "res://tests/kit/crane_ride_check.gd"
## The left leg's three members, judged in their own stage (crane ride
## clearance, 2026-12-22: the seated shin and fork platforms stood on the leg
## rig's walkways). Their ends are checked with the foot on the leg rig, then
## the shin and the fork, whose platforms moved, are each ridden end to end
## from their racks to their seats, the empty hook along the transfer lane,
## and bolted and braced as the leg build does. The spar keeps its platform.

## The transfer lane's z: empty hooks change lane there in front of the gantry.
const LANE_Z := 13.0

func run() -> void:
	if not await start("left_leg_build"):finish_as("CRANE_RIDE_LEGS");return
	bind()
	ends_clear(["shin","fork","spar"],"left_leg_build")
	# Leg S03 and foot T05 after the shin: the tailstock takes the pallet and
	# the foot rig goes home.
	if command(carrier,"advance") and await ride_route("shin",LANE_Z) and secure_member("left_leg","shin") \
			and tail_stroke("in") and command(carrier,"return") and await ride_route("fork",LANE_Z):
		secure_member("left_leg","fork")
	finish_as("CRANE_RIDE_LEGS")
