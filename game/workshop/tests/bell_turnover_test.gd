extends "res://tests/kit/crane_ride_check.gd"
## Supply through the last lip screw. Work the real floor palm and crossbars,
## then the crane's rail attachments, drives, magnets and remote dog grip.
var BELL := "booster_bell_1"
const Target = preload("res://scripts/rig_target.gd")
const Marker = preload("res://scripts/manual_cue_marker.gd")
var TRIP := "bell_over_1"
var cradle: Node
var frame: Node
var slots: Dictionary
var suffix := ""
var direction := 1
var fixed := {}
var first_pose: Transform3D

func run() -> void:
	if test_part("second") and not test_part("first"):
		suffix = "_2"
		direction = -1
		BELL = "booster_bell_2"
		TRIP = "bell_over_2"
	if await begin("booster_bell_turn" if suffix=="" else "booster_bell_turn_second"):
		bind()
		pace = 4
		cradle = game.equipment.get_equipment("bell_bed"+suffix)
		frame = game.equipment.get_equipment("bell_turnover"+suffix)
		slots = game.model.assemblies[BELL].slots.duplicate()
		if suffix!="":
			fixed = game.model.assemblies.booster_bell_1.duplicate(true)
			first_pose = game.assembly_node("booster_bell_1").global_transform
			expect(cradle.pinned and not cradle.locked and not cradle.proved and crane.next_trip()==TRIP,"Open left saddle on pinned rails")
		if await prepare_table() and await chuck() and await turn_over():await land_bell()
		if suffix!="":
			expect(game.model.assemblies.booster_bell_1==fixed and game.assembly_node("booster_bell_1").global_transform.is_equal_approx(first_pose),"First bell never leaves its index")
	finish_as("BELL_TURNOVER")

func aimed_at(machine: Node, action: String, point: Vector3, ready := true) -> bool:
	driver.look(point)
	await frames(3)
	var hit: bool = game.target.get("controller")==machine and game.target.get("action")==action
	expect(hit and game.player.is_on_floor(),"Stand and aim at "+action+" "+str(point)+" from "+str(game.player.global_position)+" got "+str(game.target.get("action",""))+" "+_said(prompt()))
	if hit and action in ["pin","rise","lock","grip"]:
		var color: Color = Target.GHOST_READY_COLOR if ready else Marker.AMBER
		expect(machine.ghost.visible and machine.ghost.material.get_shader_parameter("glow_color")==color,("Ready target at " if ready else "Amber target at ")+action)
	return hit

func cue(action: String) -> void:
	var guide: Node = game.manual_control_guidance
	expect(guide.objective.get("command")==action and not guide.asked_entries().is_empty(),
		"Control cue for "+action+" got "+str(guide.objective))

# A player can arrive from the last lip screw at any quarter turn.
# Supply that index on the north deck and use the real remaining pull.
func home_table(table: Node) -> bool:
	var trolley: Node = game.equipment.get_equipment("parts_trolley")
	trolley.apply(trolley.capture().merged({"at":[6.1,-2.6,-PI/2]},true))
	var mobile: Node = game.equipment.get_equipment("mobile_platform")
	var parked: Dictionary = mobile.capture()
	mobile.apply(parked.merged({"position":[table.global_position.x,0,.30],"yaw":PI/2,"height":1.0},true))
	table.apply(table.capture().merged({"index":3},true))
	game.manual_progress.refresh()
	await frames(4)
	driver.stage_pose("on the north deck",mobile.deck.global_position+Vector3.UP*.025)
	await frames(4)
	cue("home")
	var near: Vector3 = table.global_position+Vector3(0,1.740-table.HEIGHT,-.803)
	driver.look(near)
	await frames(3)
	var aimed: bool = game.target.get("controller")==table and str(game.target.get("action")).begins_with("rim:")
	expect(aimed and mobile.rider()==game.player and game.player.is_on_floor() and not table.source_error(BELL).is_empty(),"Reach the exposed rim before lifting "+_said(prompt()))
	if not aimed:return false
	await driver.drag(Vector2(155,0))
	await travel(80,table.home)
	await frames(4)
	expect(table.home() and table.source_error(BELL).is_empty() and game.model.assemblies[BELL].slots==slots,"Turn the fitted lip onto the table key "+table.blocked_reason)
	driver.stage_pose("clear of the mobile platform",Vector3(.40,.025,3.48))
	mobile.apply(parked)
	return table.home()

func prepare_table() -> bool:
	var table: Node = game.equipment.get_equipment("bell_table"+suffix)
	expect(game.model.milestone(BELL,"lipped") and not game.model.milestone(BELL,"ready") and table.home() and table._loaded(),"Lip secured on the keyed table")
	expect(not table.placement_error(BELL,cradle.SEAL).is_empty(),"Seal stays out until the transfer")
	crane._select_route(TRIP)
	expect(crane.ride.marks.poses().size()==4,"Four pickup marks lie on the lip: "+str(crane.ride.marks.poses().keys()))
	if not await home_table(table):return false
	if suffix!="":return true
	await frames(5)
	cue("rise")
	driver.look(cradle._cap()+Vector3.RIGHT)
	await frames(3)
	expect(cradle.ghost.visible and cradle.ghost.material.get_shader_parameter("glow_color")==Marker.AMBER,"Rise destination stays amber away from the button")
	if not await aimed_at(cradle,"rise",cradle._cap()):return false
	driver.key(KEY_E)
	await frames(12)
	expect(cradle.moving and cradle.ghost.visible and cradle.ghost.material.get_shader_parameter("glow_color")==Target.GHOST_READY_COLOR,"The palm keeps its live destination during travel")
	driver.key(KEY_E,false)
	var midway: float = cradle.height
	await frames(4)
	expect(midway>0 and midway<1 and midway==cradle.height and not cradle.pinned,"Release stops both rails "+cradle.blocked_reason)
	if not await aimed_at(cradle,"rise",cradle._cap()):return false
	driver.key(KEY_E)
	await travel(270,func():return cradle.raised)
	driver.key(KEY_E,false)
	await frames(3)
	expect(cradle.raised and not crane._ready_error(TRIP).is_empty(),"Wait for crossbar pins "+cradle.blocked_reason)
	if not cradle.raised:return false
	driver.stage_pose("south of the bed",Vector3(2.10,.025,3.48))
	await frames(4)
	cue("pin")
	if not await aimed_at(cradle,"pin",control(cradle,"pin").point):return false
	await driver.drag(Vector2(185,0),75)
	await frames(4)
	expect(cradle.pinned and crane.next_trip()==TRIP and crane._ready_error(TRIP).is_empty(),
		"Crossbars meet and set the pins "+str(cradle.capture())+" "+crane._ready_error(TRIP))
	return cradle.pinned

func stroke(machine: Node, action: String, by: Vector2, ticks: int, done: Callable) -> bool:
	if not await aimed_at(machine,action,control(machine,action).point):return false
	driver.key(KEY_E)
	await frames(2)
	if action=="lock":
		await frames(5)
		expect(cradle.catch_progress>0 and not cradle.locked and cradle.ghost.visible and cradle.ghost.material.get_shader_parameter("glow_color")==Target.GHOST_READY_COLOR,"Unobstructed catches stay green through the pull")
	elif action=="rake":await driver.circle(1.15)
	elif by!=Vector2.ZERO:
		var event := InputEventMouseMotion.new()
		event.relative = by
		game.automation.send(event)
	await travel(ticks,done)
	var why: String = machine.blocked_reason
	driver.key(KEY_E,false)
	await frames(4)
	expect(done.call(),action+" moves to its stop "+str(machine.capture())+" "+why)
	return done.call()

func chuck() -> bool:
	var error := await teleport_to_crane()
	expect(error.is_empty() and ride.rider()!=null and crane.task==TRIP,"Teleport onto the bell crane "+error+" "+crane.task)
	if not error.is_empty() or crane.task!=TRIP:return false
	await board()
	var platform: Node = game.equipment.get_equipment("mobile_platform")
	var parked: Dictionary = platform.capture()
	for stop in game.leg_layout.layout().workshop.bell_bed.platform_stops:
		platform.apply(parked.merged({"position":[stop[0],0,stop[1]],"yaw":PI/2},true))
		expect(frame.pickup_error()=="Move the mobile platform","No docking over a work stop "+str(stop))
	platform.apply(parked)
	var goal: Vector3 = ride._pickup_beam().origin
	if not await fly_legs([[Vector3(ride.hook.x,7.5,ride.hook.z),"up"],[Vector3(goal.x,7.5,goal.z),"over the table"],[goal+Vector3(.2,1.4,0),"down"]],"Empty frame "):return false
	await board()
	await frames(10)
	expect(ride.ghost_ready,"Empty bridge has a clear approach "+ride._asked)
	await hold_key(KEY_C,func():return ride.docked(),360)
	expect(ride.docked(),"Centred descent "+ride.blocked_reason+" "+panel_said)
	if not ride.docked():return false
	cue("grip")
	driver.look(ride.magnets_cap.global_position)
	await frames(2)
	driver.tap(KEY_E)
	await frames(3)
	expect(crane.attached_count()==0 and game.hud.refusal_tag.visible,"No magnets until all four jaws lock")
	if not await stroke(frame,"grip",Vector2(0,110),65,func():return frame.grip==1.0):return false
	return await engage("Lifting jaws ")

# Put an obstruction just beyond the moving chuck. The crane and all
# four contacts have to stay together when the collar runs into it.
func obstacle(at: Vector3) -> StaticBody3D:
	var barrier := StaticBody3D.new()
	var block := CollisionShape3D.new()
	var shape := SphereShape3D.new()
	shape.radius = .045
	block.shape = shape
	barrier.add_child(block)
	game.add_child(barrier)
	barrier.global_position = at
	return barrier

func obstruct() -> void:
	var barrier := obstacle(ride.load_frame*frame.pivot+Vector3(0,.70,-1.03))
	await frames(2)
	if await aimed_at(frame,"roll",control(frame,"roll").point):
		driver.key(KEY_E)
		await frames(2)
		var event := InputEventMouseMotion.new()
		event.relative = Vector2(0,195)
		game.automation.send(event)
		# Probe at one fixed speed. Varying the step could let a
		# shorter pull approach the same obstacle more closely.
		for tick in 125:
			if not frame.blocked_reason.is_empty():break
			await frames(1)
		var held_at: float = frame.roll
		await frames(3)
		expect(not frame.blocked_reason.is_empty() and frame.roll==held_at and held_at<.18 and crane.attached_count()==4,"The obstruction arrests the roll "+str(held_at)+" "+frame.blocked_reason)
		driver.key(KEY_E,false)
	barrier.free()
	await frames(3)

func turn_over() -> bool:
	expect(not frame.action_error("roll").is_empty(),"The lowered bridge cannot roll")
	await hold_key(KEY_SPACE,func():return ride.phase=="fly",200)
	if not ride.carrying():
		expect(false,"Lift to the first stop "+panel_said+" "+crane.blocked_reason)
		return false
	# Before turnover the same four shoes can set the bell down again.
	await hold_key(KEY_C,func():return not ride.carrying() and crane.motion.is_empty(),270)
	var restored: bool = game.equipment.get_equipment("bell_table"+suffix)._loaded()
	expect(restored and crane.attached_count()==4 and frame.grip==1 and game.model.assemblies[BELL].slots==slots,"The keyed table supports a return "+panel_said)
	if not restored:return false
	await hold_key(KEY_SPACE,frame.turn_ready,800)
	await travel(120,func():return ride.velocity.is_zero_approx())
	await frames(4)
	expect(frame.turn_ready() and ride.ghost_ready,"High and clear for turnover "+panel_said)
	if not frame.turn_ready():return false
	expect(not frame.action_error("rake").is_empty(),"Roll before trim")
	var axis: Vector3 = ride.load_frame*frame.pivot
	cue("roll")
	await obstruct()
	for i in 6:
		if frame.roll==1:break
		var before: float = frame.roll
		var limit := minf(1,before+34.0/(180.0-rad_to_deg(frame.stop.z)))
		if not await stroke(frame,"roll",Vector2(0,195),125,func():return frame.roll>=limit-.00001):return false
		expect((ride.load_frame*frame.pivot).distance_to(axis)<.001 and game.assembly_node(BELL).global_transform.is_equal_approx(ride.load_frame),"Grip %d rotates the load on the fixed pivot "%i+str(axis)+" to "+str(ride.load_frame*frame.pivot)+" load "+str(game.assembly_node(BELL).global_transform.origin)+" frame "+str(ride.load_frame.origin))
		if i==1:
			var saved: Dictionary = crane.capture()
			var stopped: Dictionary = frame.capture()
			var pose: Transform3D = ride.load_frame
			expect(crane.validate(saved).is_empty() and frame.validate(stopped).is_empty(),"Stopped roll can be saved")
			crane.apply(saved)
			frame.apply(stopped)
			await frames(4)
			expect(ride.load_frame.is_equal_approx(pose) and frame.roll==stopped.roll,"Brake holds the partial roll on reload")
			await board()
	cue("slew")
	if not await aimed_at(frame,"slew",control(frame,"slew").point):return false
	driver.key(KEY_E)
	await frames(2)
	var event := InputEventMouseMotion.new()
	event.relative = Vector2(-100*direction,0)
	game.automation.send(event)
	await frames(3)
	expect(frame.slew==0 and frame.notch==0 and frame.blocked_reason=="Wrong side","Only the assigned cradle is open")
	driver.key(KEY_E,false)
	await frames(3)
	if not await stroke(frame,"slew",Vector2(100*direction,0),200,func():return frame.slew==1):return false
	cue("rake")
	if not await stroke(frame,"rake",Vector2.ZERO,150,frame.oriented):return false
	expect(ride.load_frame.basis.is_equal_approx(crane.receiver_pose.basis),"Both detents agree with the cradle")
	return true

func land_bell() -> void:
	var goal: Vector3 = ride.landing().origin
	if not await fly_legs([[Vector3(goal.x,ride.load_frame.origin.y,goal.z),"over the rollers"],[goal,"lower"]],"Turned bell "):return
	await board()
	await frames(12)
	expect(ride.in_landing_zone() and ride.ghost_ready,"Land at the lit roller stops "+ride._asked)
	await hold_key(KEY_C,func():return crane._installed() and crane.motion.is_empty(),480)
	expect(crane._installed(),"Landed on three rollers "+panel_said+" "+crane.blocked_reason)
	if not crane._installed():return
	cue("lock")
	var table: Node = game.equipment.get_equipment("bell_table"+suffix)
	expect(not table.placement_error(BELL,cradle.SEAL).is_empty() and game.assembly_node(BELL).global_transform.is_equal_approx(cradle.seat),"Seat on the rollers before fitting the seal")
	var barrier := obstacle(cradle.bed.stops[cradle.side][0].transform.origin)
	if not await aimed_at(cradle,"lock",control(cradle,"lock").point,false):
		barrier.free()
		return
	expect(cradle.blocked_reason.is_empty() and cradle.motion_obstruction.is_empty() and not game.hud.refusal_tag.visible,"Looking at the obstructed grip stays quiet")
	driver.key(KEY_E)
	await frames(7)
	expect(not cradle.blocked_reason.is_empty() and game.hud.refusal_tag.visible and cradle.catch_progress==0 and cradle.ghost.material.get_shader_parameter("glow_color")==Marker.AMBER,"A blocked catch holds the seat on all four magnets")
	driver.key(KEY_E,false)
	await frames(2)
	driver.look(ride.magnets_cap.global_position)
	driver.tap(KEY_E)
	await frames(4)
	expect(crane.attached_count()==4 and game.hud.refusal_tag.visible,"Catches first")
	barrier.free()
	await frames(3)
	if not await stroke(cradle,"lock",Vector2.ZERO,65,func():return cradle.locked):return
	driver.look(ride.magnets_cap.global_position)
	driver.tap(KEY_E)
	await frames(3)
	expect(crane.attached_count()==0 and frame.opening and not frame.clear_of_bed(),"Magnets off before blades retract")
	if not await resume_extraction():return
	await hold_key(KEY_SPACE,frame.clear_of_bed,450)
	expect(frame.clear_of_bed() and frame.grip==0 and cradle.locked and table.placement_error(BELL,cradle.SEAL).is_empty(),"Frame lifts clear of the neck "+panel_said)
	expect(game.model.assemblies[BELL].slots==slots and game.model.integrity_errors().is_empty(),"Transfer retains every fitted identity")

func resume_extraction() -> bool:
	var at_seat: float = frame.yoke.global_position.y
	await hold_key(KEY_SPACE,func():return ride.phase=="fly" and frame.yoke.global_position.y>at_seat+.10,175)
	expect(frame.raised_target()!=null and frame.ghost.visible and frame.ghost.global_position.y>frame.yoke.global_position.y,"The raised destination stays lit through extraction")
	ride.controls_ui.shut()
	ride.halt()
	await driver.aim_at_teleporter()
	var stopped: Vector3 = ride.hook
	# The workshop binds delivery pages to the actual chest build.
	var first: Dictionary = game.manual_progress.chapters().filter(func(c):return c.id=="backpack")[0].steps[0]
	game.manual_progress.pin(first.owner,first.page)
	await frames(3)
	var page: Dictionary = game.manual_progress.tracked()
	expect(ride.rider()==null and crane.raised and not frame.clear_of_bed(),"On the console pad with the collar still over the bell")
	expect(page.get("chapter",{}).get("id")=="backpack" and page.index==1,"Track the later delivery before extraction "+page.get("title",""))
	expect(ride.trip()==TRIP,"The later page cannot release the crane "+ride.trip())
	var path := "user://bell_extraction_%d.json"%OS.get_process_id()
	game.save.path = path
	var saved: String = game.save.save_now()
	var restored: bool = saved.is_empty() and game.save.load_saved()
	if restored:game.save.place_player()
	game.save.path = ""
	preload("res://scripts/workshop_save.gd").delete(path)
	await frames(4)
	expect(restored and stopped.distance_to(ride.hook)<.001 and ride.trip()==TRIP and not frame.clear_of_bed() and cradle.locked,"The partial extraction survives reload "+saved)
	if not restored:return false
	game.manual_progress.pin(first.owner,first.page)
	var error := await teleport_to_crane()
	var aboard: bool = error.is_empty() and ride.rider()==game.player and crane.task==TRIP and ride.hook.distance_to(stopped)<.001 and not frame.clear_of_bed()
	expect(aboard,"The console reboards this hook without skipping clearance "+crane.task+" "+error)
	if aboard:
		game.manual_progress.unpin()
		await board()
	return aboard
