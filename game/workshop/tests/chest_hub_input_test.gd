extends "res://tests/kit/mount_bench.gd"

const HUB = "chest_hub_motor"
var drive: Node

func run() -> void:
	await run_pages(0,3)

func run_pages(first: int, last: int) -> void:
	started = Time.get_ticks_msec()
	adopt(await boot_workshop("foot"))
	for chapter in game.manual_progress._data.chapters:
		if chapter.id == HUB:chapter.after = []
	drive = game.equipment.get_equipment("hub_drive")
	work_on(HUB)
	await frames(12)
	if first==0:
		if await hung(HUB):await fit_pages(first,last)
	else:
		var error: String = game.automation.suspend_at_station(HUB,station)
		expect(error.is_empty(),"Stand D available "+error)
		for page in pages().slice(0,first):
			Stages.new(game)._fill(HUB,page.slots)
			for row in page.objectives:
				if row.op=="operate":drive.work(HUB,row.command)
		game.refresh_assembly_collision(HUB)
		await frames(5)
		await fit_pages(first,last)
	finish("CHEST_HUB_INPUT")

func tried(command: String) -> bool:
	if command=="coils":
		expect(not drive.placement_error(HUB,"CH-485__001").is_empty(),"contact ring waits for the coil sweep")
	var entries: Array = drive.controls()
	if entries.is_empty():
		expect(false,"missing control "+command)
		return false
	for x in [0,.4,-.4]:
		await aim(command,entries[0].point,front(station,x))
		if aimed("equipment","action",command):break
	if not aimed("equipment","action",command):
		expect(false,command+" unreachable "+told())
		return false
	expect(game.manual_control_guidance.objective.get("command","")==command,"guided "+command+" "+str(game.manual_control_guidance.objective)+" "+str(game.manual_progress.tracked().get("owner")))
	if command=="power":
		expect(is_instance_valid(drive.cable),"bench lead attached")
		driver.tap(KEY_E)
		await frames(8)
		await reload_stroke()
		await frames(150)
	else:
		driver.click()
		await frames(1)
		for n in 10:
			var event := InputEventMouseMotion.new()
			event.relative = Vector2.DOWN*18 if command=="flip" else Vector2.RIGHT*18
			game.automation.send(event)
			await frames(1)
			if n==1 and command in ["turn","twist","release"]:await reload_stroke()
		await let_go()
	if command=="coils":
		expect(drive.placement_error(HUB,"CH-485__001").is_empty(),"the sweep frees the contact ring")
	expect(drive._done(command),command+" done "+str(drive.capture())+" "+toast())
	return drive._done(command)

func reload_stroke() -> void:
	game.save.path = path
	var error: String = game.save.save_now()
	var before: Dictionary = drive.capture()
	var loaded: Node = await Roundtrip.boot_isolated(self,path)
	if drive._next()=="release":
		expect(drive.pressing and not loaded.equipment.get_equipment("hub_drive").pressing,"load returns the release button")
	var after: Dictionary = loaded.equipment.get_equipment("hub_drive").capture()
	# boot_isolated advances eight physics ticks. The switch stays on through the load.
	var advanced := 8.0/Engine.physics_ticks_per_second/2 if before.running else 0.0
	expect(before.stroke>0 and error.is_empty() and loaded.restored_save and before.made==after.made and is_equal_approx(before.stroke+advanced,after.stroke) and before.running==after.running,"motor saved mid-stroke "+error+" "+str(before)+" "+str(after))
	loaded.get_parent().free()
	preload("res://scripts/workshop_save.gd").delete(path)
