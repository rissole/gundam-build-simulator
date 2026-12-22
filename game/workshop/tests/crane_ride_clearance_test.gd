extends "res://tests/kit/crane_ride_check.gd"
## Ridden trips reach their lifting points and their landing (FA-02 Phase 4
## review, 2026-12-22: C01 hung its deck under the floor and its spreader bar
## on the rack posts; the right foot and the empty pallet hung theirs in the
## foot kit racks; no routine test rode them).
## 1. Every ridden route's platform is clear where its glides end and at its
##    seat (crane_ride_check.route_ends), in the foot stage's world, where
##    fixed structure, kit racks and stores stand as in every stage; KNOWN
##    lists routes blocked here, with why.
## 2. C01 ridden end to end, every free leg flown with the ride's swept moves
##    as held keys fly it: call, board, down into the pickup zone, clamp, lift,
##    across, land, seat, release, lift away and step down.
## The hip's rig trips are judged and ridden in their own stages
## (crane_ride_hip_test); the hip delivery is crane_ride_test's; the shin,
## crane_ride_routes_test's; every trip, the requested journey diagnostic's.
## Route end -> why it is blocked in this world. A listed end that comes up
## clear fails, so the list only shrinks. The arm, head and backpack entries
## are out of scope until those are built (the look demo covers the foot,
## legs and hip).
const KNOWN := {
	"left_arm pickup":"the left leg gallery stands there until the legs are docked; clear in the right_arm stage",
	"right_arm pickup":"the right leg gallery stands there until the legs are docked; clear in the right_arm stage",
	"head_top_to_fixture pickup":"the left leg gallery's stair; clear in the right_arm stage",
	"head_crown_to_fixture pickup":"the left leg gallery's deck; clear in the right_arm stage",
	"shin seat":"open, pre-existing: the seated platform overlaps the left leg gallery and the shin cradle",
	"fork seat":"open, pre-existing: the seated platform overlaps a right leg gallery leaf",
	"right_shin seat":"open, pre-existing: the seated platform overlaps the right leg gallery",
	"head_baseplate_to_fixture seat":"open, out of scope until the head is built: the seated platform overlaps the hall's PV-111 shelf",
	"backpack pickup":"open, out of scope until the backpack is built: the hip gallery's east deck (x 5.6-6.5, z 12-14.6) under the platform, in every stage",
	"head_baseplate pickup":"open, out of scope until the head is built: the hip gallery's east deck under the platform, in every stage",
	"head_top pickup":"open, out of scope until the head is built: the hip gallery's east deck under the platform, in every stage",
	"head_crown pickup":"open, out of scope until the head is built: the hip gallery's east deck under the platform, in every stage",
	"head_crown landing":"open, out of scope until the head is built: blocked at the start of its final approach, in every stage probed",
}

func run() -> void:
	if not await start("foot"):finish_as("CRANE_RIDE_CLEARANCE");return
	bind()
	ends_clear(crane.tasks.keys().filter(func(key):return ride.ridden(key)),"foot",KNOWN)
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
