extends "res://tests/kit/crane_ride_check.gd"
## Ridden trips reach their lifting points and their landing (FA-02 Phase 4
## review, 2026-12-22: C01 hung its deck under the floor and its spreader bar
## on the rack posts; the right foot and the empty pallet hung theirs in the
## then foot kit racks; no routine test rode them).
## 1. Every ridden route's platform is clear where its glides end and at its
##    seat (crane_ride_check.route_ends), in the foot stage's world, where
##    fixed structure, the parts hall and the stores stand as in every stage;
##    KNOWN lists routes blocked here, with why.
## 2. C01 ridden end to end, every free leg flown with the ride's swept moves
##    as held keys fly it: call, board, down into the pickup zone, clamp, lift,
##    across, land, seat, release, lift away and step down.
## The hip's and the legs' trips are judged and ridden in their own stages
## (crane_ride_hip_frame_test, crane_ride_hip_waist_test, crane_ride_legs_test,
## crane_ride_right_leg_test); the
## hip delivery is crane_ride_test's; every trip, the requested journey
## diagnostic's.
## Route end -> why it is blocked in this world. A listed end that comes up
## clear fails, so the list only shrinks. The arms' are out of scope until the
## arms are built (the look demo covers the foot, legs and hip).
const KNOWN := {
	"left_arm pickup":"the left leg gallery stands there until the legs are docked; clear in the right_arm stage",
	"right_arm pickup":"the right leg gallery stands there until the legs are docked; clear in the right_arm stage",
}
## Ends where the hip galleries' rails and stairs stand. These trips come after
## the hip is on the gantry, when the galleries are put away (hip_rig.gd
## galleries_needed), so they are clear in their own stages.
const HIP_GALLERIES := "the hip galleries stand there until the hip is on the gantry; put away by then"
const KNOWN_HIP := ["core pickup","core_store seat","backpack_store seat","head_right pickup",
	"head_baseplate_to_fixture seat","head_right_to_fixture seat","head_top_to_fixture seat"]
## Trips judged only in their own stage: their world never matches the foot
## stage's. The right shin's pickup platform hangs over the left spar's rack,
## and the left spar has left it by then (crane_ride_right_leg_test). The right
## arm's hangs over the right foot's stand, whose foot is on its leg by then
## (crane_ride_arm_store_test).
const OWN_STAGE := ["right_shin","right_arm_store"]

## Trips whose way down meets something in this world, found 2026-12-26 and not
## yet judged one by one: a load meeting the rig it lands in farther than 30 cm
## from its seat, equipment that is elsewhere by then, or a real fault. Judge
## each in its own stage; the list only shrinks.
## Judged so far: cassette, clear where it flies (crane_ride_arm_store_test); here
## the leg cart still stands on its landing.
const WAY_OPEN := [
	"shin","fork","spar","right_shin","right_fork","right_spar",
	"right_foot","chest_store","core_store","backpack_store","cassette","left_arm",
	"right_arm","head_baseplate_to_fixture","head_left_to_fixture","head_right_to_fixture","head_top","head_top_to_fixture",
	"outer_shell"]

func run() -> void:
	if not await start("foot"):finish_as("CRANE_RIDE_CLEARANCE");return
	bind()
	var known: Dictionary=KNOWN.duplicate()
	for end in KNOWN_HIP:known[end]=HIP_GALLERIES
	ends_clear(crane.tasks.keys().filter(func(key):return ride.ridden(key) and key not in OWN_STAGE),"foot",known)
	ways_clear(crane.tasks.keys().filter(func(key):return ride.ridden(key) and key!="right_arm_store"),"foot",WAY_OPEN)
	for key in ["foot_cradle","right_foot","empty_pallet"]:expect(ride.ridden(key),key+" is ridden")
	if fill_to_cradle():await ride_route("foot_cradle",NAN,Vector3(-2.0,0,0))
	finish_as("CRANE_RIDE_CLEARANCE")

## The left foot's frame-up steps until C01 is the next pickup.
func fill_to_cradle() -> bool:
	var jig=game.equipment.get_equipment("foot_jig")
	for step in [func():return stages._foot_fill("foot",["F01","F02"]),
			func():return game.automation.suspend_at_station("forefoot","foot_carriage"),
			func():return stages._foot_fill("forefoot",["F04"]),
			func():return stages.command(jig,"clamps"),
			func():return stages.command(jig,"toe"),
			func():return stages.jog(jig,"roll+"),
			func():return stages._foot_fill("foot",["F08","F09"]),
			func():return stages._foot_fill("forefoot",["F10"]),
			func():return stages.jog(jig,"roll-"),
			func():return stages._foot_fill("foot",["F12","F13"]),
			func():return stages._foot_fill("forefoot",["F14","F15"])]:
		var error: String=step.call()
		if not error.is_empty():expect(false,"the left foot's frame-up reaches C01: "+error);return false
	expect(crane.next_route()=="foot_cradle","C01 is the next pickup: "+crane.next_route())
	return crane.next_route()=="foot_cradle"
