extends "res://tests/kit/mount_bench.gd"
## Isolate the page with the new movement. Previous fittings use the picker supply.
const CASES = {"drag":["stick_1",11],"swing":["stick_2",12],"light":["screen_1",10],
	"main":["screen_main",9],"charge":["door_springs",4],"throw":["pilot_door",16],
	"flip":["screen_1",4],"bearing":["stick_1",1]}
var drive: Node

func run() -> void:
	started = Time.get_ticks_msec()
	for part in CASES:
		if not test_part(part):continue
		await section(CASES[part][0],CASES[part][1]-1)
		finish("COCKPIT_INPUT")
		return

func section(id: String, index: int) -> void:
	adopt(await boot_workshop("foot"))
	for chapter in game.manual_progress._data.chapters:
		if chapter.id==id:chapter.after = []
	drive = game.equipment.get_equipment("cockpit_bench")
	work_on(id)
	await frames(4)
	if index==0:
		if not await hung(id):return
	else:
		var error: String = Stages.new(game).supply_cockpit(id,index)
		expect(error.is_empty(),"supply "+error)
		game.refresh_assembly_collision(id)
		await frames(3)
	if not await fit_pages(index,index):return
	if index+1==pages().size():expect(at(id)=="station:"+id+"_rack","bench clear")

func tried(command: String) -> bool:
	var entries: Array = drive.controls().filter(func(e):return e.action==command)
	if entries.is_empty():
		expect(false,"missing control "+command)
		return false
	var trial: Dictionary = drive.recipes[build].trials[command]
	for x in [0,.4,-.4,.8,-.8]:
		await aim(command,entries[0].point,front(station,x))
		if aimed("equipment","action",command):break
	expect(aimed("equipment","action",command),command+" reachable "+told())
	expect(game.manual_control_guidance.objective.get("command","")==command,"guided "+command)
	if trial.motion in ["store","gas1","gas2","light"]:
		driver.tap(KEY_E)
	else:
		await driver.drag(drive._way(trial.motion)*260,6)
	await frames(3)
	if trial.motion!="store":
		expect(drive.active==command and drive.travel>0,"visible travel "+command)
		for i in 32:
			if drive.made.has(command):break
			drive.physics(.1)
	await frames(3)
	expect(drive.made.has(command),command+" done "+str(drive.capture())+" "+toast())
	return drive.made.has(command)

func aim(label: String, point: Vector3, feet: Vector3) -> void:
	await driver.stage_aim(label,point,feet,1)
	driver.look(point)
	game.automation.refresh_target()
	await bring_carried()
	game.hud.refresh()
