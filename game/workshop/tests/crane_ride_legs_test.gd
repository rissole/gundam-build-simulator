extends "res://tests/kit/crane_ride_check.gd"
## The left leg's three members, judged in their own stage (crane ride
## clearance, 2026-12-22: the seated shin and fork platforms stood on the leg
## rig's walkways). Their ends are checked with the foot on the leg rig, then
## the shin and the fork, whose platforms moved, are each ridden end to end
## from their racks to their seats, the empty hook along the transfer lane,
## and bolted and braced as the leg build does. The spar keeps its platform.

## The transfer lane's z: empty hooks change lane there in front of the gantry.
const LANE_Z := 13.0

## Lowered away from its place, the platform stands on the floor while the member
## still hangs over it: the crane stopped there without a word (2026-12-26).
func fly_to(goal: Vector3, leg: String) -> bool:
	if leg.ends_with("the loaded rise"):
		var kept: Transform3D=ride.load_frame
		var told: String="Raise the crane platform off the floor."
		ride.load_frame.origin=Vector3(10,kept.origin.y,2);crane._refresh()
		ride.load_frame.origin.y+=ride.DECK_REST+.3-ride._deck_world().y;ride.velocity=Vector3.ZERO;crane._refresh();await board()
		game.player.rotation.y=0
		var said: Array=await heard([KEY_C],150)
		expect(said==["",told] and ride._load_low()>.2 and absf(ride._deck_world().y-ride.DECK_REST)<.01,leg+": held C stands the platform on the floor, the load %.3f m over it, and says so: "%ride._load_low()+str(said))
		await steady_on_floor(KEY_D,"table",told,leg+": ")
		await hold_key(KEY_SPACE,func():return ride._deck_world().y>.3,90)
		expect(ride._deck_world().y>.3 and ride.blocked_reason.is_empty(),leg+": held Space lifts it off again: "+ride.blocked_reason)
		ride.load_frame=kept;ride.velocity=Vector3.ZERO;crane._refresh();await board()
	return await super(goal,leg)

func run() -> void:
	if not await start("left_leg_build"):finish_as("CRANE_RIDE_LEGS");return
	bind()
	ends_clear(["shin","fork","spar"],"left_leg_build")
	# Leg S03 and foot T05 after the shin: the tailstock takes the pallet and
	# the foot rig goes home.
	if dock(carrier) and await ride_route("shin",LANE_Z) and secure_member("left_leg","shin") \
			and tail_stroke("in") and send_home(carrier) and await ride_route("fork",LANE_Z):
		secure_member("left_leg","fork")
	finish_as("CRANE_RIDE_LEGS")
