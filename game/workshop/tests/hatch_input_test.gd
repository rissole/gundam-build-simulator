extends "res://tests/kit/mount_bench.gd"

var drive: Node

func run() -> void:
	started = Time.get_ticks_msec()
	adopt(await boot_workshop("foot"))
	drive = game.equipment.get_equipment("hatch_drive")
	for chapter in game.manual_progress._data.chapters:
		if chapter.id.begins_with("hatch_"):chapter.after = []
	if test_part("catch"):
		work_on("hatch_catch")
		await frames(4)
		if await take_root():await fit_pages(0,pages().size()-1)
	elif test_part("motor"):
		await frames(4)
		if await hung("hatch_opener"):await fit_pages(0,0)
	elif test_part("planets") or test_part("output"):
		work_on("hatch_opener")
		var first := 1 if test_part("planets") else 3
		await supply_before(first)
		for page in pages().slice(0,first):
			drive.work(build,page.objectives.back().command)
		await fit_pages(first,2 if first==1 else 5)
	finish("HATCH_INPUT")

func take_root() -> bool:
	var d: Dictionary = game.runtime.definition(build)
	var shelf: Node3D = game.bins[d.slots[d.root_slot].accepts]
	var point := middle(build)
	var feet: Vector3 = point+shelf.global_basis.z*1.2
	await aim(build,point,Vector3(feet.x,.025,feet.z))
	expect(aimed("assembly","build",build),"take "+build+" "+told())
	if not aimed("assembly","build",build):return false
	driver.tap(KEY_E)
	await frames(4)
	return await set_on_bench()

func tried(command: String) -> bool:
	var entries: Array = drive.manual_control_entries({"command":command})
	if entries.is_empty():
		expect(false,"missing control "+command)
		return false
	for x in [0,.4,-.4,.8,-.8]:
		await aim(command,entries[0].point,front(station,x))
		if aimed("equipment","action",command):break
	expect(aimed("equipment","action",command),command+" reachable "+told())
	expect(game.manual_control_guidance.objective.get("command","")==command,"guided "+command)
	await driver.drag(Vector2(220,220),4)
	await frames(4)
	if drive.returning:drive.physics(1.0)
	await frames(3)
	expect(drive.made.has(command),command+" done "+str(drive.capture())+" "+toast())
	return drive.made.has(command)

func aim(label: String, point: Vector3, feet: Vector3) -> void:
	await driver.stage_aim(label,point,feet,1)
	driver.look(point)
	game.automation.refresh_target()
	await bring_carried()
	game.hud.refresh()
