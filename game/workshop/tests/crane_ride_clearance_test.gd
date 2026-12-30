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
## Both cup flights need the fitted neck and locked joint. By then the forks
## and their beams (including the braces attached to stock) are on the legs,
## and the chest has left its store. Both cup input cases sweep every end and
## the whole approach again in chest_cup before flying the route.
const KNOWN := {
	"socket_rim seat":"the stored knee fork occupies the future trestles",
	"socket_saddle pickup":"the chest still waits in its store",
	"left_arm pickup":"the left leg gallery stands there until the legs are docked; clear in the right_arm stage",
	"right_arm pickup":"the right leg gallery stands there until the legs are docked; clear in the right_arm stage",
}
## Ends where the hip galleries' rails and stairs stand. These trips come after
## the hip is on the gantry, when the galleries are put away (hip_rig.gd
## galleries_needed), so they are clear in their own stages.
const HIP_GALLERIES := "the hip galleries stand there until the hip is on the gantry; put away by then"
const KNOWN_HIP := ["core pickup","backpack_store seat","head_right pickup",
	"head_right_to_fixture seat","head_top_to_fixture seat"]
## Trips judged only in their own stage: their world never matches the foot
## stage's. The right shin's pickup platform hangs over the left spar's rack,
## and the left spar has left it by then (crane_ride_right_leg_test). The right
## arm's hangs over the right foot's stand, whose foot is on its leg by then
## (crane_ride_arm_store_test). The engine cart's platform lands where the right
## upper-leg beam lies until the right leg is built (flange_ride_test, axle_ride_test, base_ride_test).
const OWN_STAGE := ["right_shin","right_arm_store","flange_1","axle_1","axle_2","base_1"]
## Both legs' knee forks and upper-leg beams wait where the neck's trestles stand later: the trestles say "Finish the legs
## first" until those four are on. Judged and ridden in chest_neck_crane_input_test.
const NECK := ["top_plate","neck_flange","neck_spoke","neck_nest","neck_foot","neck_on"]

## Trips whose way down meets something in this world -> why it may, judged
## 2026-12-26 in the stage that makes the trip, drawn triangles against drawn
## triangles. The list only shrinks.
## Real: the load comes down through the heavy module rig's open jaws. The rig
## has to change for it (playtest checklist, "Loads through the heavy module
## rig's jaws").
const JAWS := "a real clash: the heavy module rig's jaws open straight up, into the load's way"
## The load's collision blocks touch the leg cart by under 10 mm.
const GRAZE := "its blocks graze the leg cart; what is drawn is clear"
## The right upper-leg beam lies where the engine cart's platform lands, until the right leg is built.
const CART := "the right upper-leg beam lies there here; clear where it flies (flange_ride_test, axle_ride_test, base_ride_test)"
const WAY_OPEN := {
	"socket_rim":"the beam brace and knee fork still wait in stock",
	"shin":GRAZE,"fork":GRAZE,"right_shin":GRAZE,"right_fork":GRAZE,
	"outer_shell":"its blocks touch the leg cart, and the ankle brace at the seat; what is drawn is clear",
	"right_foot":"the Foot cradle's toe carriage stands in the way here; clear where it flies",
	"cassette":"the leg cart stands on its landing here; clear where it flies (crane_ride_arm_store_test)",
	"left_arm":"the gantry stands in the way here; clear where it flies",
	"right_arm":"the gantry stands in the way here; clear where it flies",
	"front_plate":"the lower gantry is shut here; its page opens it (leg_armour_gantry_test)",
	"flange_1":CART,"axle_1":CART,"axle_2":CART,"base_1":CART,
	"chest_store":JAWS,"backpack_store":JAWS,"head_baseplate_to_fixture":JAWS,
	"head_left_to_fixture":JAWS,"head_right_to_fixture":JAWS,"head_top_to_fixture":JAWS,
}

func run() -> void:
	if not await start("foot"):finish_as("CRANE_RIDE_CLEARANCE");return
	bind()
	_check_knees()
	var known: Dictionary=KNOWN.duplicate()
	for end in KNOWN_HIP:known[end]=HIP_GALLERIES
	ends_clear(crane.tasks.keys().filter(func(key):return ride.ridden(key) and key not in OWN_STAGE+NECK),"foot",known)
	ways_clear(crane.tasks.keys().filter(func(key):return ride.ridden(key) and key!="right_arm_store" and key not in NECK),"foot",WAY_OPEN.keys())
	_off_the_racks()
	for key in ["foot_cradle","right_foot","empty_pallet"]:expect(ride.ridden(key),key+" is ridden")
	if fill_to_cradle():await ride_route("foot_cradle",NAN,Vector3(-2.0,0,0))
	finish_as("CRANE_RIDE_CLEARANCE")

## What the crane takes from the chest's open racks comes straight up past everything that lies there in stock, so in any
## order: only the upper one of a pile goes first.
func _off_the_racks() -> void:
	var keep: String=crane.task;var caught: Array[String]=[];var count:=0;var bodies:={}
	var keys: Array=crane.tasks.keys().filter(func(key):return ride.ridden(key) and str(crane.tasks[key].source_support).begins_with("chest_") and str(crane.tasks[key].source_support).contains("_rack"))
	for key in keys:crane._select_route(key);bodies[key]=crane.load_body
	for key in keys:
		crane._select_route(key);count+=1
		var from: Transform3D=preload("res://scripts/hangar_layout.gd").authored_pose(crane.tasks[key].source_pose)
		var own: Array[RID]=[]
		MotionSweep.collect_rids(bodies[key],own)
		for other in keys:
			if other!=key and Vector2(bodies[other].global_position.x-from.origin.x,bodies[other].global_position.z-from.origin.z).length()<.01 and bodies[other].global_position.y>from.origin.y:MotionSweep.collect_rids(bodies[other],own)
		var hit: Dictionary=EquipmentRegistry.Motion.sweep(crane,[{"shapes":crane.load_geometry().shapes,"linear":true,"margin":-.003}],4,func(p):return from.translated(Vector3.UP*p*1.2),own)
		if not hit.is_empty():caught.append("%s: %s"%[key,hit.get("collider")])
	crane._select_route(keep);crane._refresh()
	expect(count>15 and caught.is_empty(),"%d loads come straight up off the chest's racks past all that lies there: %s"%[count,"; ".join(caught)])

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

## Only the continuous knees bridge gaps in the old stepped solids.
## Test the entire bay behind each mast against the loads along every
## authored leg, including routes with known clashes elsewhere.
func _check_knees() -> void:
	var keep: String = crane.task
	var blocked := []
	var count := 0
	for key in crane.tasks:
		crane._select_route(key)
		var bounds := AABB()
		for item in crane.load_geometry().shapes:
			var box = MotionSweep.local_bounds(item.shape)
			if box==null:continue
			var local: AABB = item.transform*box
			bounds = local if bounds==AABB() else bounds.merge(local)
		for i in range(1,crane.route.size()):
			var a: Transform3D = crane.route[i-1]
			var b: Transform3D = crane.route[i]
			var sweep: AABB = (a*bounds).merge(b*bounds)
			if not a.basis.is_equal_approx(b.basis):
				# A sphere encloses every intervening orientation.
				sweep = AABB(a.origin,Vector3.ZERO).expand(b.origin).grow((bounds.get_center().abs()+bounds.size/2).length())
			for x in [8.8,17.2]:
				if sweep.intersects(AABB(Vector3(x-.2,0,31.4),Vector3(.4,2.87,1.48))):blocked.append([key,i])
			count+=1
	crane._select_route(keep)
	expect(count>0 and blocked.is_empty(),"Knee bays clear of "+str(count)+" crane load strokes "+str(blocked))
