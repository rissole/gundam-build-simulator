extends "res://tests/chest_liners_input_test.gd"

func run() -> void:await socket_page("chest_trial",31,31)

func socket_page(stage: String, first: int, index: int, side := "") -> void:
	if "--left" in OS.get_cmdline_user_args():side = "left_"
	var owner := side+ID
	started = Time.get_ticks_msec()
	adopt(await boot_workshop(side+stage))
	drive = game.equipment.get_equipment(side+"socket_fork")
	expect(Stages.new(game)._socket_pages(first,index,side).is_empty(),"earlier socket pages")
	game.manual_progress.pin(owner,index)
	await frames(6)
	var page: Dictionary = game.runtime.definition(owner).manual[index]
	for row in page.objectives:
		if row.op=="operate":
			if row.command in drive.trial.CRANE:await fly(row.command)
			elif row.command in drive.trial.FLOOR:await floor_trip(row.command)
			elif row.command in drive.WHEEL or row.command=="collar":await control(row.command)
			else:await stroke(row.command)
			if not drive._done(row.command):break
		else:
			for sid in row.slots:
				await put(owner,sid)
				if not filled(owner,sid):finish("SOCKET");return
	expect(page_done(owner,index),"complete "+page.title)
	finish("SOCKET")

func floors(point: Vector3) -> Array:
	if drive.side.is_empty():return super(point)
	return super(drive.point(point)).map(func(feet):return drive.point(feet))

func stroke(key: String) -> void:
	stand = Vector3.ZERO
	if key=="clamp_rack":
		expect(drive.action_error("tray_ring")=="Sling the outer half","keeper stays until slung")
		expect(drive.action_error("sling_inner")=="Outer half first","inner half stays captive")
		expect(drive.placement_error(drive.ID,drive.part("CH-831__001"))=="Lock the rack","bridge cannot start early")
	var active: Array = drive.controls()
	expect(not active.is_empty() and active[0].action==key,"offered "+key)
	if active.is_empty():return
	var seen := await aim_from_floor(key,func():return active[0].point,func():return target().get("action")==key and game.automation.access_error().is_empty())
	expect(seen,key+" reachable "+shown())
	if not seen:return
	driver.click()
	await frames(1)
	for i in 18:
		var event := InputEventMouseMotion.new()
		event.relative = drive.trial.direction(key)*20
		game.automation.send(event)
		await frames(1)
		if i==3:
			expect(drive.stroke>0 and drive.stroke<1,key+" partial")
			expect(drive.validate(drive.capture()).is_empty(),key+" has a valid support")
			if drive.trial.ROUTES.has(key) or key in ["draw_outer","draw_inner","retract","tray_ring"]:
				var id: String = drive.trial.selected(key)
				expect(game.model.assemblies[id].location=="support:"+drive.trial.HOOK,key+" stays on the hook")
		if drive._done(key):break
	driver.click(MOUSE_BUTTON_LEFT,false,false)
	await frames(3)
	expect(drive._done(key),"finished "+key)
	if key in ["lock_deep","lock_near"]:expect(drive.action_error(key)=="Saddle locked","no loaded release")
	if key=="stow":
		for id in [drive.trial.A,drive.trial.B]:
			expect(game.model.assemblies[id].location=="support:"+id+"_saddle" and game.model.milestone(id,"ready"),"seven pieces retained on "+id)
		expect(filled(drive.ID,drive.part("R-40__CH004")) and drive._done("rack_ring"),"same keeper on rack")

# The spine passes below the cup. Use the player's crouch to look
# under the lip, returning to standing for the next shelf pickup.
func aim(label: String, point: Vector3, feet: Vector3) -> void:
	await super(label,point,feet)
	var low := label not in ["plug_screws","bridge_screws"] and (point.y<.96 or label.contains("H-16050") or label=="shoe_screws") and point.distance_to(drive.point(CENTER))<2.0
	if low!=game.crouched:
		driver.tap(KEY_C)
		await frames(20)
		driver.look(point)
		await frames(3)
		await bring_carried()

# Supply the empty flight and the cross-hall leg. Drive both contact
# strokes through the platform. The retained ball never enters free flight.
func fly(key: String) -> void:
	var crane = game.equipment.get_equipment("service_crane")
	var ride = crane.ride
	var task: String = drive.trial.CRANE[key]
	if key in ["pull","slack"]:
		var code := KEY_SPACE if key=="pull" else KEY_C
		driver.key(code)
		await frames(32)
		expect(drive.stroke>0 and drive.stroke<1 and not ride.release_error().is_empty(),"tension retains the eye")
		if key=="pull":
			expect(drive.trial.dial.text!="0 kg","dial climbs")
			driver.key(code,false)
			await frames(2)
			await saves("pull under load")
			driver.key(code)
		for i in 130:
			if drive._done(key):break
			await frames(1)
		driver.key(code,false)
		await frames(2)
		expect(drive.trial.dial.text==("500 kg" if key=="pull" else "0 kg"),key+" dial")
		if key=="slack":
			expect(ride.release_error().is_empty(),"slack releases the eye")
			await magnets(ride)
			expect(crane.attached_count()==0,"eye clear")
			ride.controls_ui.shut()
		return
	expect(crane.next_trip()==task,key+" next "+crane.next_trip())
	ride._bring(task)
	ride.hook = ride._pickup_beam().origin+Vector3.UP*.2
	crane._refresh()
	for i in 60:
		ride.drive(Vector3.DOWN,.05)
		if ride.docked():break
	expect(ride.docked() and ride.engage_error().is_empty(),key+" dock "+ride.blocked_reason+" "+ride.engage_error())
	if not ride.docked():return
	if key=="hook_ball":
		game.player.global_position = ride._deck_world()+Vector3.UP*.05
		game.player.velocity = Vector3.ZERO
		await frames(3)
		expect(ride.controls_ui.open().is_empty(),"operate from deck")
		await magnets(ride)
		expect(drive.proof_attached(),"eye engaged")
		return
	ride._attach()
	for i in 120:
		ride.drive(Vector3.UP,.05)
		if crane.moving:
			var held: String = ride.held_motion
			ride.held_motion = ""
			crane.physics(.05)
			ride.held_motion = held
		if ride.carrying() and ride.phase=="fly":break
	expect(ride.carrying(),key+" lift "+crane.blocked_reason+" "+ride.blocked_reason)
	if not ride.carrying():return
	expect(game.model.assemblies[crane.uid].location=="support:crane_rigging","carried by the service crane")
	if key=="lower_first":await saves("half under load")
	ride.load_frame = ride.landing()
	crane._refresh()
	for i in 150:
		ride.drive(Vector3.DOWN,.05)
		if crane.moving:
			var held: String = ride.held_motion
			ride.held_motion = ""
			crane.physics(.05)
			ride.held_motion = held
		if crane._installed():break
	expect(crane._installed() and ride.release_error().is_empty(),key+" landed "+crane.blocked_reason+" "+ride.blocked_reason)
	if crane._installed():expect(crane.receiver_pose.origin.distance_to(drive.trial.pose(crane.uid,crane.receiver_support).origin)<.0001,"rim centre "+str(crane.receiver_pose.origin)+" "+str(drive.trial.pose(crane.uid,crane.receiver_support).origin))
	if crane._installed():ride._release()
	await frames(2)

func magnets(ride: Node) -> void:
	driver.look(ride.magnets_cap.global_position)
	expect(target().get("action")=="ride:magnets","aim at magnet switch "+shown())
	driver.tap(KEY_E)
	await frames(3)

func park_hook(at: Vector3, turn := 0.0) -> void:
	var hoist: Node = drive.trial.hoist
	var way := Basis(Vector3.UP,turn)
	var frame := Transform3D(way,Vector3(at.x,0,at.z)+way*Vector3.BACK*float(hoist.data.reach))
	hoist._stand(frame)
	hoist.height = at.y
	hoist._pose()
	await frames(2)

func floor_trip(key: String) -> void:
	var trial: Node = drive.trial
	var id: String = trial.selected(key)
	if not trial.attached():
		await park_hook(trial.hook_at(id,trial.source(key),trial.upright(key)))
		await sling(key)
		expect(trial.attached(),"take "+key)
		if not trial.attached():return
		if key.begins_with("sling"):return
		expect(not drive.action_error(key).is_empty(),"no early release "+key)
		var high: Vector3 = trial.hoist.hook()
		high.y = 2.62
		await park_hook(high)
	else:
		var clear: Vector3 = trial.hoist.hook()
		clear.z = drive.CENTER.z+2.07
		await park_hook(clear)
	expect(game.model.assemblies[id].location=="support:"+trial.HOOK and trial.hoist.carrying_fixture(),"hook retains "+key)
	if key in ["recover","draw_outer"]:await saves(key+" under load")
	var goal: Vector3 = trial.hook_at(id,trial.target_pose(key),drive._done("upright"))
	if key.begins_with("lift") or key=="recover":
		# The ball's cradle is at the north end of its rack, its shelves south of it.
		await park_hook(goal+Vector3.UP*.12,PI if key=="recover" else 0.0)
		await lower_to(goal.y)
	else:await park_hook(goal)
	await sling(key)
	expect(drive._done(key),"finish "+key)
	expect(trial.attached()==key.begins_with("draw"),"hook through saddle lock "+key)
	await frames(3)

# Supply the cross-hall leg, then reach the actual sling from clear floor.
func sling(key: String) -> void:
	stand = Vector3.ZERO
	var point: Vector3 = drive.controls()[0].point
	var places := []
	for radius in [1.05,1.35,.8]:
		for i in 12:
			places.append(Vector3(point.x,.04,point.z)+Vector3.RIGHT.rotated(Vector3.UP,i*TAU/12)*radius)
	var seen := await aim_from_floor(key,func():return point,func():return target().get("action")==key and game.automation.access_error().is_empty(),places)
	expect(seen,"sling reachable "+key+" "+shown())
	if seen:
		driver.tap(KEY_E)
		await frames(3)

func lower_to(height: float) -> void:
	var hoist: Node = drive.trial.hoist
	var knob: Vector3 = hoist.parts.Knob.global_transform*Vector3(0,.02,0)
	await driver.stage_aim("lower",knob,hoist.to_global(Vector3(0,0,1.15)))
	await frames(4)
	driver.look(knob)
	expect(target().get("action")=="lower","aim at valve "+shown())
	driver.key(KEY_E)
	await frames(3)
	var twist := InputEventMouseMotion.new()
	twist.relative = Vector2(-200,0)
	game.automation.send(twist)
	for i in 150:
		await frames(1)
		if hoist.height<=height+.005 or not hoist.blocked_reason.is_empty():break
	expect(absf(hoist.height-height)<=.005,"lower on the valve "+hoist.blocked_reason+" "+str(hoist.height-height))
	driver.key(KEY_E,false)
	await frames(3)
