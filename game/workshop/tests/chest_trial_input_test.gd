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
			if row.command in drive.WHEEL or row.command=="collar":await control(row.command)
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
			if key in ["lower_first","recover","draw_outer","pull"]:await saves(key+" under load")
		if drive._done(key):break
	driver.click(MOUSE_BUTTON_LEFT,false,false)
	await frames(3)
	expect(drive._done(key),"finished "+key)
	if key=="pull":expect(drive.trial.dial.text=="500 kg","proof load")
	if key=="slack":expect(drive.trial.dial.text=="0 kg","slack")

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
