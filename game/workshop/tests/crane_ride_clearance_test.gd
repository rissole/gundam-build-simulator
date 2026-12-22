extends "res://tests/kit/stage_section.gd"
## Ridden trips reach their lifting points and their landing (FA-02 Phase 4
## review, 2026-12-22: C01 hung its deck under the floor and its spreader bar
## on the rack posts; the right foot and the empty pallet hung theirs in the
## foot kit racks; no routine test rode them).
## 1. Every ridden route: the platform's own sweep (crane_ride._platform_sweep,
##    as the glides run it) is clear where the dock glide ends (the beam on the
##    lifting points, the empty spreader bar under the hook), where the landing
##    glide ends (the start of the final approach) and at the seat, which the
##    crane's own final approach reaches without sweeping the platform. Checked
##    in the foot stage's world, where fixed structure, kit racks and stores
##    stand as in every stage; KNOWN lists routes blocked here, with why.
## 2. C01 ridden end to end, every free leg flown with the ride's swept moves
##    as held keys fly it: call, board, down into the pickup zone, clamp, lift,
##    across, land, seat, release, lift away and step down. The other ridden
##    trips are crane_ride_test's (hip), crane_ride_routes_test's (shin) and
##    the requested journey diagnostic's.
## Route -> why its pickup or landing is blocked in this world. A listed route
## that comes up clear fails, so the list only shrinks.
const KNOWN := {
	"left_arm pickup":"the left leg gallery stands there until the legs are docked; clear in the right_arm stage",
	"right_arm pickup":"the right leg gallery stands there until the legs are docked; clear in the right_arm stage",
	"head_top_to_fixture pickup":"the left leg gallery's stair; clear in the right_arm stage",
	"head_crown_to_fixture pickup":"the left leg gallery's deck; clear in the right_arm stage",
	"socket_l pickup":"a hip component under the deck in this stage; not judged in its own stage",
	"socket_l seat":"a hip component under the deck in this stage; not judged in its own stage",
	"socket_r seat":"a hip component under the deck in this stage; not judged in its own stage",
	"shin seat":"open, pre-existing: the seated platform overlaps the left leg gallery and the shin cradle",
	"fork seat":"open, pre-existing: the seated platform overlaps a right leg gallery leaf",
	"right_shin seat":"open, pre-existing: the seated platform overlaps the right leg gallery",
	"head_baseplate_to_fixture seat":"open, pre-existing: the seated platform overlaps the hall's PV-111 shelf",
	"backpack pickup":"open, pre-existing: the hip gallery's east deck (x 5.6-6.5, z 12-14.6) under the platform, in every stage",
	"head_baseplate pickup":"open, pre-existing: the hip gallery's east deck under the platform, in every stage",
	"head_top pickup":"open, pre-existing: the hip gallery's east deck under the platform, in every stage",
	"head_crown pickup":"open, pre-existing: the hip gallery's east deck under the platform, in every stage",
	"head_crown landing":"open, pre-existing: blocked at the start of its final approach, in every stage probed",
	"hip_bearing pickup":"open, pre-existing: the left socket stand (z 8.6) under the platform; its flight stalls in hip_waist",
	"hip_lean pickup":"open, pre-existing: the right socket stand (z 8.6) under the platform",
}
## Flight step per frame, metres: held keys at full speed, coarser for time.
const STEP := .15
var crane: Node
var ride: Node3D

func run() -> void:
	if not await start("foot"):finish();return
	crane=game.equipment.get_equipment("service_crane");ride=crane.ride
	route_ends()
	if fill_to_cradle():await ride_cradle()
	finish()

func _raised(beam: Transform3D) -> Transform3D:
	var from:=beam;from.origin+=Vector3.UP*.3
	return from

## The last 0.3 m of each glide, through the ride's own sweep.
func route_ends() -> void:
	var keep: String=crane.task;var station: String=crane.station
	var blocked: Array[String]=[]
	for key in crane.tasks.keys():
		if not ride.ridden(key):continue
		crane._select_route(key);crane.station="source";ride._configure_route()
		ride.phase="dock"
		var pickup: Transform3D=crane._station_beam("source",false)
		var ends: Dictionary={"pickup":ride._platform_sweep(_raised(pickup),pickup)}
		ride.phase="approach"
		var landing: Transform3D=crane._load_beam(crane.route[crane.route.size()-3])
		ends["landing"]=ride._platform_sweep(_raised(landing),landing)
		# The crane's own final approach does not sweep the platform: check its seat too.
		var seat: Transform3D=crane._station_beam("receiver",false)
		ends["seat"]=ride._platform_sweep(_raised(seat),seat)
		ride.phase=""
		for end in ends:
			var name: String=key+" "+end
			if KNOWN.has(name):
				expect(not ends[end].is_empty(),name+" is clear now: drop it from KNOWN")
			elif not ends[end].is_empty():blocked.append(name+": "+ends[end])
	crane._select_route(keep);crane.station=station;ride._configure_route();crane._refresh()
	expect(blocked.is_empty(),"every ridden route's platform is clear at its pickup, landing approach and seat: "+"; ".join(blocked))
	for key in ["foot_cradle","right_foot","empty_pallet"]:expect(ride.ridden(key),key+" is ridden")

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

func hold(code: int, until: Callable, limit: int = 900) -> bool:
	game.scripted_controls[code]=true
	for tick in limit:
		if until.call():break
		await frames(1)
	game.scripted_controls[code]=false;await frames(2)
	return until.call()

func keep_aboard() -> void:
	game.player.global_position=ride._deck_world()+Vector3(0,.05,0);game.player.velocity=Vector3.ZERO

func board() -> void:
	keep_aboard();await frames(3)
	if not ride.controls_ui.is_open:ride.controls_ui.open()

## Flies the hook (empty) or the load frame (loaded) to `goal` in straight
## steps, each swept by the ride as a held key's step is.
func fly_to(goal: Vector3, leg: String) -> bool:
	for i in 2000:
		var at: Vector3=ride.load_frame.origin if crane._crane_owned() else ride.hook
		if at.distance_to(goal)<.01:return true
		var error: String=ride._move((goal-at).limit_length(STEP))
		if not error.is_empty():
			expect(false,"C01 ride: "+leg+" is clear: "+error+" at "+str(at));return false
		keep_aboard();await frames(1)
	expect(false,"C01 ride: "+leg+" arrives");return false

func ride_cradle() -> void:
	expect(crane.request("ride:call").is_empty(),"Call platform sends C01's platform")
	for tick in 1500:
		if ride.phase!="call":break
		await frames(1)
	expect(ride.phase=="fly","the platform lands beside the console: "+ride.blocked_reason)
	await board()
	ride.request("operate")
	var pickup: Vector3=ride._pickup_beam().origin
	var high: float=7.5
	if not await fly_to(Vector3(ride.hook.x,high,ride.hook.z),"the rise"):return
	if not await fly_to(Vector3(pickup.x,high,pickup.z),"the crossing to the cradle rack"):return
	if not await fly_to(Vector3(pickup.x,pickup.y+.5,pickup.z),"the descent to the pickup zone"):return
	await board()
	expect(ride.in_pickup_zone(),"the hook hangs in C01's pickup zone")
	await hold(KEY_C,func():return crane.attached_count()==crane.required_ends and ride.phase=="")
	expect(crane.attached_count()==crane.required_ends,"lowering in the zone clamps both magnets on C01: "+ride.blocked_reason)
	if crane.attached_count()!=crane.required_ends:return
	await hold(KEY_SPACE,func():return ride.phase=="fly")
	expect(ride.carrying(),"held Space lifts C01 off its rack: "+ride.blocked_reason)
	if not ride.carrying():return
	var land: Vector3=crane.route[crane.route.size()-3].origin
	var at: Vector3=ride.load_frame.origin
	if not await fly_to(Vector3(at.x,land.y,at.z),"the loaded rise"):return
	if not await fly_to(land,"the loaded crossing to the jig"):return
	await board()
	expect(ride.in_landing_zone(),"C01 hangs in its landing zone")
	await hold(KEY_C,func():return crane._installed() and crane.motion.is_empty(),1500)
	expect(crane._installed(),"held C seats C01 on the jig: "+ride.blocked_reason+" "+crane.blocked_reason)
	if not crane._installed():return
	var error: String=ride.request("magnets")
	expect(error.is_empty() and crane.attached_count()==0,"the platform's magnet switch lets C01 go: "+error)
	var seat_y: float=ride._deck_world().y
	await hold(KEY_SPACE,func():return ride.phase=="fly" and ride._deck_world().y>seat_y+1.0,400)
	expect(ride.phase=="fly","the empty hook lifts away: "+ride.blocked_reason)
	# Step off: the empty deck flies clear of the jig and sets down on the floor.
	if not await fly_to(ride.hook+Vector3(-2.0,0,0),"the empty move west"):return
	if not await fly_to(Vector3(ride.hook.x,ride.DECK_REST-ride._deck_offset().y,ride.hook.z),"the empty descent to the floor"):return
	expect(absf(ride._deck_world().y-ride.DECK_REST)<.01,"the empty deck rests on the floor beside the jig: "+str(ride._deck_world()))

func finish() -> void:
	var passed=checks.all(func(check):return check.passed)
	print("CRANE_RIDE_CLEARANCE ","PASS " if passed else "FAIL ",checks.size()," checks")
	if game!=null:game.free()
	quit(0 if passed else 1)
