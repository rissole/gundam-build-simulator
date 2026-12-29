extends "res://tests/kit/mount_bench.gd"

func begin() -> void:
	started = Time.get_ticks_msec()
	adopt(await boot_workshop("foot"))
	work_on("head_eye")
	var core = preload("res://scripts/core_parts.gd")
	expect(not core._models.keys().any(func(f):return f.contains("/head/")),"Camera models stay closed until the drawer or manual is used")
	latch = game.equipment.get_equipment("eye_drive")
	for chapter in game.manual_progress._data.chapters:
		if chapter.id == build:chapter.after = []
	await frames(12)

func run() -> void:
	await begin()
	if await hung(build):await fit_pages(0,1)
	finish("EYE_BENCH")

func taken(sid: String) -> bool:
	if sid.begins_with("HD-603__"):await pose_to(station,Basis(Vector3.RIGHT,deg_to_rad(-98)))
	if sid.begins_with("HD-633__") or sid.begins_with("HD-640__") or sid.begins_with("HD-641__"):await pose_to(station,Basis(Vector3.UP,PI))
	if sid.begins_with("HD-648__"):await pose_to(station,Basis.IDENTITY)
	if sid.begins_with("H-06016__") and int(sid.right(3))>=3:await pose_to(station,Basis(Vector3.UP,PI/2))
	if sid.begins_with("HD-657__") or sid.begins_with("OR-169__"):await pose_to(station,Basis(Vector3.UP,PI))
	return await super(sid)

func tried(command: String) -> bool:
	await frames(4)
	if command=="run":await pose_to(station,Basis.IDENTITY)
	if not await at_hand(command):return false
	if command in ["run","store"]:
		driver.tap(KEY_E)
		await frames(3)
		if command=="run":
			expect(latch.running and latch.light.visible,"The ring lights on power")
			await frames(78)
			expect(latch.amount>.32 and latch.amount<.52,"Iris cycle in progress")
			await frames(135)
			expect(latch.made.has("run"),"The eye looks up")
		else:expect(latch.stored(),"The eye stands in the head aisle")
		return latch.made.has(command)
	expect(latch.arrows.visible,command+" direction before touching")
	if command == "lift":
		await stroke("lift",game.runtime.node(build).global_basis.y)
	else:
		driver.click()
		await frames(2)
		for tick in 140:
			var event := InputEventMouseMotion.new()
			event.relative = Vector2.RIGHT.rotated(tick*PI/6)*12
			game.automation.send(event)
			await frames(1)
			if latch.amount>=1:break
		await let_go()
	expect(latch.made.has(command),command+" by hand")
	return latch.made.has(command)

func aim(label: String, point: Vector3, feet: Vector3) -> void:
	await driver.stage_aim(label,point,feet,2)
	driver.look(point)
	await bring_carried()
	game.hud.refresh()

func section(first: int, last: int) -> void:
	await begin()
	await supply_eye_pages(first)
	await fit_pages(first,last)
	finish("EYE_SECTION")

func supply_eye_pages(first: int) -> void:
	var error: String = game.automation.suspend_at_station(build,station)
	expect(error.is_empty(),"Hang the camera foot "+error)
	for page in pages().slice(0,first):
		for row in page.objectives:
			if row.op=="operate":latch.work(build,row.command)
			else:Stages.new(game)._fill(build,row.slots)
	game.refresh_assembly_collision(build)
	await frames(4)

func turned(title: String) -> bool:
	if moved.has(title):return false
	moved[title] = true
	await pose_to(station,Basis(Vector3.UP,PI) if work.stands[station].pose.is_equal_approx(Basis.IDENTITY) else Basis.IDENTITY)
	return true
