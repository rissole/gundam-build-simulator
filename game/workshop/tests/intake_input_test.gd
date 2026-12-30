extends "res://tests/kit/mount_bench.gd"

const SECTIONS = {"frame": [0, 2], "rails": [3, 5], "vanes": [6, 9], "duct": [10, 11], "rods": [12, 14], "motor": [15, 17], "hub": [18, 20], "fan": [21, 23], "filter": [24, 27]}
var drive: Node

func run() -> void:
	started = Time.get_ticks_msec()
	for side in ["right","left"]:
		for section in SECTIONS:
			if test_part(side+"_"+section):
				await check_pages("intake_"+side,SECTIONS[section][0],SECTIONS[section][1])
				finish("INTAKE_INPUT")
				return

func check_pages(id: String, first: int, last: int) -> void:
	adopt(await boot_workshop("foot"))
	for chapter in game.manual_progress._data.chapters:
		if chapter.id.begins_with(id):chapter.after = []
	drive = game.equipment.get_equipment("intake_drive")
	work_on(id)
	await frames(4)
	if first==0:
		var shelf: Node3D = game.bins[game.runtime.definition(id).slots[game.runtime.definition(id).root_slot].accepts]
		var point := middle(id)
		var feet: Vector3 = point+shelf.global_basis.z*1.2
		await aim("bottom rail",point,Vector3(feet.x,.025,feet.z))
		expect(aimed("assembly","build",id),"take bottom rail "+told())
		driver.tap(KEY_E)
		await frames(4)
		if not await set_on_bench():return
	else:
		var error: String = game.automation.suspend_at_station(id,station)
		expect(error.is_empty(),"long hold "+error)
		for page in pages().slice(0,first):
			if not page.slots.is_empty():Stages.new(game)._fill(id,page.slots)
			for row in page.objectives:
				if row.op=="operate":drive.work(id,row.command)
		game.refresh_assembly_collision(id)
		await frames(3)
	if not await fit_pages(first,last):return
	if last==27:
		expect(at(id)=="station:"+id+"_rack","bench clear")
		game.save.path = path
		var saved: String = game.save.save_now()
		expect(saved.is_empty(),"save rack "+saved)
		var loaded: Node = await Roundtrip.boot_isolated(self,path)
		expect(loaded.restored_save and loaded.model.assemblies[id].location==at(id) and loaded.model.milestone(id,"ready"),"intake kept on shelf")
		loaded.get_parent().free()
		preload("res://scripts/workshop_save.gd").delete(path)

func tried(command: String) -> bool:
	var entries: Array = drive.controls()
	if entries.is_empty():
		expect(false,"missing control "+command)
		return false
	for x in [0,.4,-.4,.8,-.8]:
		await aim(command,entries[0].point,front(station,x))
		if aimed("equipment","action",command):break
	expect(aimed("equipment","action",command),command+" reachable "+told())
	expect(game.manual_control_guidance.objective.get("command","")==command,"guided "+command)
	if command.ends_with("_seal"):
		driver.tap(KEY_E)
	else:
		await driver.drag(Vector2(220,220),4)
		if command.ends_with("try-vanes"):await driver.drag(Vector2(-220,0),4)
		if command.ends_with("try-fan"):
			expect(drive.coast>0 and not drive.made.has(command),"fan runs on")
			for tick in 101:drive.physics(.1)
	await frames(4)
	expect(drive.made.has(command),command+" done "+str(drive.capture())+" "+toast())
	return drive.made.has(command)

func aim(label: String, point: Vector3, feet: Vector3) -> void:
	await driver.stage_aim(label,point,feet,1)
	driver.look(point)
	game.automation.refresh_target()
	await bring_carried()
	game.hud.refresh()
