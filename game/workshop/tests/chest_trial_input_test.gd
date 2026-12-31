extends "res://tests/chest_liners_input_test.gd"

func run() -> void:await socket_page("chest_trial",31,31)

func socket_page(stage: String, first: int, index: int) -> void:
	started = Time.get_ticks_msec()
	adopt(await boot_workshop(stage))
	drive = game.equipment.get_equipment("socket_fork")
	expect(Stages.new(game)._socket_pages(first,index).is_empty(),"earlier socket pages")
	game.manual_progress.pin(ID,index)
	await frames(6)
	var page: Dictionary = game.runtime.definition(ID).manual[index]
	for row in page.objectives:
		if row.op=="operate":
			if row.command in drive.trial.CRANE:await fly(row.command)
			elif row.command in drive.trial.FLOOR:await floor_trip(row.command)
			elif row.command in drive.WHEEL or row.command=="collar":await control(row.command)
			else:await stroke(row.command)
			if not drive._done(row.command):break
		else:
			for sid in row.slots:
				await put(ID,sid)
				if not filled(ID,sid):finish("SOCKET");return
	expect(page_done(ID,index),"complete "+page.title)
	finish("SOCKET")

func stroke(key: String) -> void:
	stand = Vector3.ZERO
	if key=="clamp_rack":
		expect(drive.action_error("tray_ring")=="Sling the outer half","keeper stays until slung")
		expect(drive.action_error("sling_inner")=="Outer half first","inner half stays captive")
		expect(drive.placement_error(ID,"CH-831__001")=="Lock the rack","bridge cannot start early")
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
			if key=="pull":expect(drive.trial.dial.text!="0 kg","dial climbs")
			expect(drive.validate(drive.capture()).is_empty(),key+" has a valid support")
			if drive.trial.ROUTES.has(key) or key in ["draw_outer","draw_inner","retract","tray_ring"]:
				var id: String = drive.trial.selected(key)
				expect(game.model.assemblies[id].location=="support:"+drive.trial.HOOK,key+" stays on the hook")
			if key in ["lower_first","recover","draw_outer","pull"]:await saves(key+" under load")
		if drive._done(key):break
	driver.click(MOUSE_BUTTON_LEFT,false,false)
	await frames(3)
	expect(drive._done(key),"finished "+key)
	if key=="pull":expect(drive.trial.dial.text=="500 kg","proof load")
	if key=="slack":expect(drive.trial.dial.text=="0 kg","slack")
	if key in ["lock_deep","lock_near"]:expect(drive.action_error(key)=="Saddle locked","no loaded release")
	if key=="stow":
		for id in [drive.trial.A,drive.trial.B]:
			expect(game.model.assemblies[id].location=="support:"+id+"_saddle" and game.model.milestone(id,"ready"),"seven pieces retained on "+id)
		expect(filled(ID,"R-40__CH004") and drive._done("rack_ring"),"same keeper on rack")

# The spine passes below the cup. Use the player's crouch to look
# under the lip, returning to standing for the next shelf pickup.
func aim(label: String, point: Vector3, feet: Vector3) -> void:
	await super(label,point,feet)
	var low := label not in ["plug_screws","bridge_screws"] and (point.y<.96 or label.contains("H-16050") or label=="shoe_screws") and point.distance_to(CENTER)<2.0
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
		var way := Vector3.UP if key=="pull" else Vector3.DOWN
		for i in 45:
			ride.drive(way,.05)
			if i==12:
				expect(drive.stroke>0 and drive.stroke<1 and not ride.release_error().is_empty(),"tension retains the eye")
				if key=="pull":await saves("pull under load")
			if drive._done(key):break
		expect(drive.trial.dial.text==("500 kg" if key=="pull" else "0 kg"),key+" dial")
		if key=="slack":
			expect(ride.release_error().is_empty(),"slack releases the eye")
			ride._release()
			await frames(3)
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
	ride._attach()
	if key=="hook_ball":return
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

func park_hook(at: Vector3) -> void:
	var hoist: Node = drive.trial.hoist
	var frame := Transform3D(Basis.IDENTITY,Vector3(at.x,0,at.z+hoist.data.reach))
	hoist._stand(frame)
	hoist.height = at.y
	hoist._pose()
	await frames(2)

func floor_trip(key: String) -> void:
	var trial: Node = drive.trial
	var id: String = trial.selected(key)
	if not trial.attached():
		await park_hook(trial.hook_at(id,trial.source(key),trial.upright(key)))
		expect(drive.request(key).is_empty() and trial.attached(),"take "+key)
		if not trial.attached():return
		if key.begins_with("sling"):return
		expect(not drive.action_error(key).is_empty(),"no early release "+key)
		var high: Vector3 = trial.hoist.hook()
		high.y = 2.62
		await park_hook(high)
	else:
		var clear: Vector3 = trial.hoist.hook()
		clear.z = 8.1
		await park_hook(clear)
	expect(game.model.assemblies[id].location=="support:"+trial.HOOK and trial.hoist.carrying_fixture(),"hook retains "+key)
	if key in ["recover","draw_outer"]:await saves(key+" under load")
	await park_hook(trial.hook_at(id,trial.target_pose(key),drive._done("upright")))
	var error: String = drive.request(key)
	expect(error.is_empty() and drive._done(key),"finish "+key+" "+error)
	expect(trial.attached()==key.begins_with("draw"),"hook through saddle lock "+key)
	await frames(3)
