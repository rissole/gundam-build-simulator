extends "res://tests/kit/harness.gd"
## Expensive diagnostic (run on request): the whole build from a fresh
## workshop with every crane trip ridden, as the player does since 2026-12-19.
## Each trip calls the platform at the console, boards, snaps onto the lifting
## points, lifts (the arms upend over their rig), lands with held C (the core is
## driven along its guide into the dock), releases from the platform before any
## fastening and lifts the empty hook away. Travel between pickup and landing is
## placed, not flown; clearance along it is the spatial study's. Stages without a
## crane trip use the shared stage driver. Feel is the user's playtest.
const Stages=preload("res://scripts/build_stages.gd")
var game: Node
var stages: RefCounted
var crane: Node
var ride: Node3D
var times: Dictionary = {}
## Set RIDE_SHOTS to a folder in a windowed run to save the rider's view at the
## pickup, the landing and the seat of every trip (a requested visual review).
var shots: String = OS.get_environment("RIDE_SHOTS")

func shot(task: String, moment: String, target: Vector3) -> void:
	if shots.is_empty():return
	PlayerDriver.new(game).look(target)
	for i in 4:await RenderingServer.frame_post_draw
	game.get_viewport().get_texture().get_image().save_png(shots.path_join("%02d-%s-%s.png"%[times.size()+1,task,moment]))

func _initialize() -> void:call_deferred("run")

func run() -> void:
	game=await boot_workshop()
	stages=Stages.new(game);crane=game.equipment.get_equipment("service_crane");ride=crane.ride
	for stage in stages.stages():
		var errors: Array=stages.stage_errors(stage)
		if not errors.is_empty():expect(false,stage+" starts from a consistent workshop: "+"; ".join(errors));break
		if stage=="complete":break
		var error: String=await complete(stage)
		expect(error.is_empty(),stage+" completes with ridden trips: "+error)
		if not error.is_empty():break
		await frames(1)
	print("RIDE_TIMES ",JSON.stringify(times))
	expect(times.size()==crane.tasks.size(),"every crane trip was ridden: %d of %d"%[times.size(),crane.tasks.size()])
	finish()

func complete(stage: String) -> String:
	match stage:
		"pelvis":return await pelvis()
		"left_leg_build":return await leg_build("left")
		"right_leg_build":return await leg_build("right")
		"chest":return await chest()
		"core":return await core()
		"backpack":return await backpack()
		"left_arm":return await arm("left")
		"right_arm":return await arm("right")
		"pauldrons":return await pauldrons()
		"head":return await head()
		"head_sensors":return await head_sensors()
	return stages.complete(stage)

func equipment(id: String) -> Node:return game.equipment.get_equipment(id)

func hold(code: int, until: Callable, limit: int) -> bool:
	game.scripted_controls[code]=true
	for tick in limit:
		if until.call():break
		await frames(1)
	game.scripted_controls[code]=false;await frames(2)
	return until.call()

## Keep the rider on the deck after the hook is placed.
func board() -> void:
	game.player.global_position=ride._deck_world()+Vector3(0,.05,0);game.player.velocity=Vector3.ZERO
	await frames(3)

## One ridden trip, ending with the load seated, released and the hook lifted away.
func trip(task: String) -> String:
	var started: int=Time.get_ticks_msec()
	if crane.next_route()!=task:return "next pickup is "+crane.next_route()+", not "+task
	# Open, the upper leaves fold a wing over the crown's store: the manual
	# closes them for that one trip.
	var error: String=stages.gantry_front("upper",task!="head_crown_to_fixture")
	for front in crane.tasks[task].get("needs_front",[]):
		if error.is_empty():error=stages.gantry_front(front,true)
	if task.ends_with("_arm") and error.is_empty():error=stages.gantry_front("lower",true)
	if not error.is_empty():return error
	ride.controls_ui.shut()
	game.player.global_position=crane.console_node.global_position+Vector3(0,0,.9);await frames(2)
	error=crane.request_console("ride:call") if crane.console.is_open else crane.request("ride:call")
	if not error.is_empty():return "call: "+error
	for tick in 3000:
		if ride.phase!="call":break
		await frames(1)
	if ride.phase!="fly":return "call held: "+ride.blocked_reason
	await board()
	error=ride.request("operate")
	if not error.is_empty():return "operate: "+error
	# Placed over the pickup inside its capture zone.
	ride.hook=ride._pickup_beam().origin+Vector3.UP*minf(.5,float(ride.route().pickup_capture.height)*.5);ride.velocity=Vector3.ZERO;ride._pose()
	await board()
	if not ride.controls_ui.is_open:ride.controls_ui.open()
	if not ride.in_pickup_zone():return "hook placed outside the pickup zone"
	await shot(task,"1-pickup",crane.load_pose().origin)
	if not await hold(KEY_C,func():return ride.docked(),600):return "pickup snap: "+ride.blocked_reason
	error=ride.request("magnets")
	if not error.is_empty() or crane.attached_count()!=crane.required_ends:return "engage: "+error
	if not await hold(KEY_SPACE,func():return ride.phase=="fly" and ride.carrying(),1500):return "lift: "+ride.blocked_reason+" "+crane.blocked_reason
	# Placed at the landing capture point.
	ride.load_frame=crane.route[crane.route.size()-3];ride.velocity=Vector3.ZERO;crane._refresh()
	await board()
	if not ride.controls_ui.is_open:ride.controls_ui.open()
	if not ride.in_landing_zone():return "load placed outside the landing zone"
	await shot(task,"2-landing",crane.route.back().origin)
	if not await hold(KEY_C,func():return crane._installed() and crane.motion.is_empty() and ride.phase=="",2400):return "landing: "+ride.blocked_reason+" "+crane.blocked_reason
	await shot(task,"3-seated",crane.load_pose().origin)
	error=ride.release_error()
	if not error.is_empty():return "release refused: "+error
	error=ride.request("magnets")
	if not error.is_empty() or crane.attached_count()>0:return "release: "+error
	var seat_y: float=ride._deck_world().y
	if not await hold(KEY_SPACE,func():return ride.phase=="fly" and ride._deck_world().y>seat_y+1.0,600):return "empty hook lift-off: "+ride.blocked_reason
	ride.controls_ui.shut()
	game.player.global_position=crane.console_node.global_position+Vector3(0,0,.9);await frames(2)
	times[task]=Time.get_ticks_msec()-started
	print("RIDDEN ",task," ",times[task]," ms")
	return ""

## Send the empty hook home so the next stage starts parked.
func park() -> String:
	ride.controls_ui.shut()
	if ride.flying() and not crane._crane_owned():ride.end_flight()
	var error: String=stages.gantry_front("upper",true)
	if error.is_empty() and crane.station!="park":error=stages.command(crane,"go:park")
	if error.is_empty():error=stages.gantry_front("upper",false)
	if error.is_empty():error=stages.gantry_front("lower",false)
	return error

func pelvis() -> String:
	var fixture=equipment("module_supports")
	var error: String=stages._commands(fixture,["lock:yaw","lock:lean"])
	if error.is_empty():error=await trip("pelvis")
	for index in range(4):
		if error.is_empty():error=stages.command(fixture,"jaw:"+str(index))
	return error if not error.is_empty() else park()

func leg_build(side: String) -> String:
	var owner=side+"_leg"
	var error: String=await trip("foot" if side=="left" else "right_foot")
	if error.is_empty():error=stages.command(equipment("foot_carrier"),"advance")
	if not error.is_empty():return error
	for member in ["shin","fork","spar"]:
		error=await trip(member if side=="left" else "right_"+member)
		if not error.is_empty():return error
		stages._fill(owner,game.runtime.definition(owner).slots.keys().filter(func(sid):return sid not in ["shin","fork","spar"]))
		if not crane.secured():return owner+" "+member+": bolts fitted after the release did not secure it."
		var braces=equipment("joint_restraints")
		for fixture in braces.fixtures:
			if fixture.owner==owner and fixture.spec.milestone==member+"_secured":
				error=stages.command(braces,"engage:"+fixture.id)
				if not error.is_empty():return error
	return park()

func chest() -> String:
	var error: String=stages.command(equipment("module_supports"),"template:chest")
	if error.is_empty():error=await trip("chest_store")
	if error.is_empty():error=await trip("chest")
	if not error.is_empty():return error
	stages._fill("pelvis",game.runtime.definition("pelvis").milestones.chest_secured.filter(func(sid):return sid!="chest"))
	stages._fill("pelvis",["chest/service_1","chest/service_2"])
	return park()

func core() -> String:
	var error: String=stages.command(equipment("module_supports"),"template:core")
	if error.is_empty():error=await trip("core_store")
	if error.is_empty():error=await trip("core")
	if error.is_empty():error=stages._commands(equipment("core_guide"),["bolt:0","bolt:1","bolt:2","bolt:3","connection"])
	return error if not error.is_empty() else park()

func backpack() -> String:
	var pack=equipment("backpack_hinge")
	var error: String=stages.command(equipment("module_supports"),"template:backpack")
	if error.is_empty():error=await trip("backpack_store")
	if error.is_empty():error=await trip("backpack")
	if not error.is_empty():return error
	stages._fill("chest",pack.spec.hinge_slots)
	error=stages._commands(pack,["strut:0","strut:1"])
	if not error.is_empty():return error
	stages._fill("chest",pack.spec.strut_slots)
	error=stages._commands(pack,["lock:0","lock:1"])
	if not error.is_empty():return error
	stages._fill("chest",pack.spec.service_slots)
	# The hinge closes on its own drive: no crane comes back.
	error=stages._commands(pack,["lock:0","lock:1","close","latch:0","latch:1","cover:0","cover:1"])
	return error if not error.is_empty() else park()

func arm(side: String) -> String:
	var rail=equipment("leg_rail")
	var error: String=""
	if side=="left":
		error=stages.index_to(rail,rail.spec.lanes.parking)
		if error.is_empty():error=await trip("cassette")
	else:error=await trip("right_arm_store")
	if error.is_empty():error=await trip(side+"_arm")
	if not error.is_empty():return error
	var shoulder=equipment(side+"_shoulder")
	stages._fill("chest",shoulder.spec.structural_slots.filter(func(sid):return sid!=side+"_arm"))
	if not shoulder.brakes or shoulder.tension!=0:return side+" shoulder did not take the released arm: brakes %s tension %s"%[shoulder.brakes,shoulder.tension]
	stages._fill("chest",shoulder.spec.service_slots)
	return park()

func pauldrons() -> String:
	for side in ["left","right"]:
		var receiver=equipment(side+"_pauldron_receiver")
		var error: String=await trip(side+"_pauldron")
		if not error.is_empty():return error
		stages._fill(receiver.spec.owner,receiver.spec.retention_slots)
		stages._fill(receiver.spec.owner,receiver.spec.closure_slots)
		for operation in receiver.spec.operations:
			error=receiver.request("release:"+operation.id)
			if not error.is_empty():return side+" "+operation.id+": "+error
	return park()

func head() -> String:
	for uid in ["head_baseplate","head_left","head_right","head_top"]:
		var error: String=stages.command(equipment("module_supports"),"template:"+uid)
		if error.is_empty():error=await trip(uid+"_to_fixture")
		if error.is_empty():error=await trip(uid)
		if not error.is_empty():return error
		stages._fill(equipment(uid+"_receiver").spec.owner,equipment(uid+"_receiver").spec.retention_slots)
	return park()

func head_sensors() -> String:
	for uid in ["head_sensors","head_faceplate","head_mask"]:
		var receiver=equipment(uid+"_receiver")
		var error: String=stages._shelf_item(uid)
		if not error.is_empty():return error
		for sid in receiver.spec.get("captive_slots",[]):
			error=receiver.request("fasten:"+sid)
			if not error.is_empty():return error
		stages._fill("chest",receiver.spec.retention_slots)
	var error: String=stages.command(equipment("module_supports"),"template:head_crown")
	if error.is_empty():error=await trip("head_crown_to_fixture")
	if error.is_empty():error=await trip("head_crown")
	if not error.is_empty():return error
	stages._fill("chest",equipment("head_crown_receiver").spec.retention_slots)
	return park()

func finish() -> void:
	var passed=checks.all(func(check):return check.passed)
	write_evidence("res://verification/crane-ride-journey.json",{"scope":"the whole build with every crane trip ridden; placed travel; no walking or player review","checks":checks})
	print("CRANE_RIDE_JOURNEY ","PASS " if passed else "FAIL ",checks.size()," checks")
	if game!=null:game.free()
	quit(0 if passed else 1)
