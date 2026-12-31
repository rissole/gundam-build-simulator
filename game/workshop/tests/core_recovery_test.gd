extends "res://tests/core_nose_input_test.gd"
## One input stream, from the last pad to the rear dock. Run the ride's
## normal key handler between rendered frames. No pose jumps on the flight.
var crane: Node
var ride: Node
var controls: Node

func run() -> void:
	started = Time.get_ticks_msec()
	adopt(await boot_workshop("core_close"))
	saddles = game.equipment.get_equipment("core_saddles")
	controls = game.equipment.get_equipment("core_controls")
	crane = game.equipment.get_equipment("service_crane")
	ride = crane.ride
	game.save = Save.new(game,"user://core-flight-%s.json"%OS.get_process_id())
	await last_pad()
	if game.model.milestone(SHELL,"built"):await fly()
	Save.delete(game.save.path)
	finish("CORE_RECOVERY")

func last_pad() -> void:
	var stages := Stages.new(game)
	var error := stages.finish_lid(21)
	for id in ["core_pad_far","core_pad_near"]:
		if error.is_empty():error = stages._on_stand(id)
		if error.is_empty():stages._fill(id)
	if error.is_empty():error = stages._mount_cylinder("core_pad_far",SHELL,"pad_far")
	expect(error.is_empty(),"one pad left "+error)
	if not error.is_empty():return
	await frames(8)
	expect(not crane._ready_error("core").is_empty(),"pickup waits for the last pad")
	await carry_to_rig("pad_near")
	if not filled(SHELL,"pad_near"):return
	for sid in page_slots(SHELL,21).slice(2):
		stand = Vector3.ZERO
		await put(SHELL,sid)
		if not filled(SHELL,sid):return
	await frames(10)
	expect(stages.stage_errors("core").is_empty(),"final bolt completes the drum")

func button(cap: Node3D) -> void:
	driver.look(cap.global_position)
	await frames(2)
	driver.tap(KEY_E)
	await frames(3)

func hold(code: Key, done: Callable) -> bool:
	driver.key(code)
	for tick in 1500:
		if done.call() or not ride.controls_ui.is_open:break
		await frames(1)
	driver.key(code,false)
	await frames(2)
	expect(done.call(),"held "+OS.get_keycode_string(code)+" "+ride.phase+" "+ride.blocked_reason+" "+crane.blocked_reason)
	return done.call()

func position() -> Vector3:return ride.load_frame.origin if crane._crane_owned() else ride.hook

func leg(goal: Vector3) -> bool:
	driver.look_angles(0)
	var held: Dictionary = {}
	for i in 1800:
		var left := goal-position()
		if left.length()<.16 and ride.velocity.length()<.1:break
		var way: Vector3 = left-ride.velocity.abs()*ride.velocity/(2*float(ride.spec.get("braking",3.0)))
		var local: Vector3 = game.player.global_basis.inverse()*way
		var wants := {KEY_W:local.z<-.06,KEY_S:local.z>.06,KEY_A:local.x<-.06,KEY_D:local.x>.06,KEY_C:local.y<-.06,KEY_SPACE:local.y>.06}
		for key in wants:
			if held.get(key,false)!=wants[key]:driver.key(key,wants[key])
		held = wants
		if i%5==4:await frames(1)
		else:
			ride.controls_ui.physics(.04)
			game.player.global_position=ride._deck_world()+Vector3.UP*.05
			game.player.velocity=Vector3.ZERO
		if not ride.blocked_reason.is_empty() or not ride.controls_ui.is_open or ride.phase!="fly":
			print("Flight transition ",ride.blocked_reason," open ",ride.controls_ui.is_open," ",ride.phase)
			break
	for key in held:driver.key(key,false)
	await frames(2)
	var ok: bool = position().distance_to(goal)<.4 or ride.phase in ["dock","approach"]
	expect(ok,"flight to "+str(goal)+" reached "+str(position())+" "+ride.blocked_reason+" "+ride.phase)
	return ok

func fly() -> void:
	var parts: Dictionary = game.model.assemblies.power_core.slots.duplicate()
	var error: String = await driver.teleport_to_crane()
	expect(error.is_empty() and crane.task=="core" and ride.rider()!=null,"the console calls the core trip "+error+" "+crane.task)
	if ride.rider()==null:return
	await button(ride.operate_cap)
	expect(ride.controls_ui.is_open,"operate "+shown())
	if not ride.controls_ui.is_open:return
	var pickup: Vector3 = ride._pickup_beam().origin
	if not await leg(Vector3(ride.hook.x,7.5,ride.hook.z)):return
	if not await leg(Vector3(pickup.x,7.5,pickup.z)):return
	if not await leg(pickup+Vector3.UP*.5):return
	if not await hold(KEY_C,func():return ride.docked()):return
	await button(ride.magnets_cap)
	expect(crane.attached_count()==2,"both magnets grip "+shown())
	if crane.attached_count()!=2:return
	var access := game.equipment.get_equipment("workshop_access") as Node
	if not access.front_opened("upper"):await button(ride.upper_cap)
	expect(access.front_opened("upper"),"the gantry switch opens the upper leaves "+shown())
	if not await hold(KEY_SPACE,func():return ride.carrying() and ride.phase=="fly"):return
	expect(not ride.release_error().is_empty(),"cannot release above the saddles")
	expect(not crane._sweep(ride.load_frame,crane.source_pose.translated(Vector3.DOWN*.5)).is_empty(),"free flight cannot cross the rig")
	if not await hold(KEY_C,func():return crane.motion=="down" and crane.progress>.91):return
	var returning: Dictionary = crane.capture()
	var return_errors: Array = crane.validate(returning)
	expect(return_errors.is_empty(),"return with closing clamps validates: "+str(return_errors))
	var saved_return: String = game.save.save_now()
	var resumed: bool = saved_return.is_empty() and game.save.load_saved()
	await frames(8)
	crane = game.equipment.get_equipment("service_crane")
	ride = crane.ride
	expect(resumed and crane.motion=="down" and is_equal_approx(crane.progress,returning.progress),"resume at the same clamp stroke "+saved_return+" "+Save.notice)
	if not resumed:return
	if ride.rider()==null:
		error = await driver.teleport_to_crane()
		expect(error.is_empty(),"rejoin returning platform "+error)
	await button(ride.operate_cap)
	if not await hold(KEY_C,func():return crane._waiting("core") and crane.motion.is_empty()):return
	expect(crane.load_body.global_transform.is_equal_approx(crane.source_pose),"the drum sits on both saddles")
	await button(ride.magnets_cap)
	expect(ride.docked(),"release on the saddles")
	await button(ride.magnets_cap)
	if not await hold(KEY_SPACE,func():return ride.carrying() and ride.phase=="fly"):return
	if not await leg(Vector3(pickup.x,12,pickup.z)):return
	var airborne: Transform3D = ride.load_frame
	var failure: String = game.save.save_now()
	var restored: bool = failure.is_empty() and game.save.load_saved()
	await frames(8)
	expect(restored and ride.carrying() and ride.load_frame.is_equal_approx(airborne),"same load restored in flight "+failure+" "+Save.notice)
	if not restored:return
	access = game.equipment.get_equipment("workshop_access")
	controls = game.equipment.get_equipment("core_controls")
	crane = game.equipment.get_equipment("service_crane")
	ride = crane.ride
	if ride.rider()==null:
		error = await driver.teleport_to_crane()
		expect(error.is_empty(),"rejoin platform "+error)
	await button(ride.operate_cap)
	if not await leg(Vector3(pickup.x,18,13)):return
	var land: Vector3 = ride.landing().origin
	if not await leg(Vector3(land.x,18,13)):return
	if not access.front_opened("upper"):await button(ride.upper_cap)
	for tick in 700:
		if access.front_open("upper") or not access.moving:break
		await frames(1)
	expect(access.front_open("upper"),"upper leaves fully open "+access.blocked_reason)
	if not await leg(Vector3(land.x,18,land.z)):return
	if not await leg(land+Vector3.UP*.15):return
	if not await hold(KEY_C,func():return crane._installed() and crane.motion.is_empty()):return
	await button(ride.magnets_cap)
	expect(crane.attached_count()==0,"release both magnets")
	expect(game.model.assemblies.power_core.parent=="chest_base" and game.model.assemblies.power_core.slots==parts,"the player's core and all fitted identities docked")
	expect(controls.glow==1 and controls.lamps.all(func(l):return l.light_energy>0 and game.runtime.node("chest_base").is_ancestor_of(l)),"the same heart lights the chest")
