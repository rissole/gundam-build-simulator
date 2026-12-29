extends "res://tests/kit/leg_engine_bench.gd"
const Tray = preload("res://scripts/pedal_bench.gd")
var tray: Node

func begin() -> void:
	started = Time.get_ticks_msec()
	adopt(await boot_workshop("foot"))
	tray = game.equipment.get_equipment("pedal_bench")
	for chapter in game.manual_progress._data.chapters:
		if chapter.id == "cockpit_pedals":chapter.after = []
	await frames(10)

func work_on(id: String) -> void:
	build = id
	station = game.runtime.definition(id).only_station
	bench = bench_of(station)

func hung(id := Tray.AIR) -> bool:
	work_on(id)
	var drawer: Node3D = game.components.drawer_of(id)
	if drawer == null:return await super(id)
	var point: Vector3 = drawer.global_transform*Vector3(0,.02,.27)
	var feet: Vector3 = point+drawer.global_basis.z*1.2
	await aim("piston rods",point,Vector3(feet.x,.025,feet.z))
	expect(aimed("assembly","build",id),"rod in drawer: "+told()+" "+shown())
	driver.tap(KEY_E)
	await frames(4)
	expect(at(id) == "held","E takes rod: "+at(id)+" "+toast())
	return at(id) == "held" and await set_on_bench()

func carried_over(sid: String) -> bool:
	work_on(sid)
	var held := await grasped()
	work_on(Tray.BASE)
	return held

func pages(first: int, last: int) -> bool:
	var chapter: Dictionary = game.manual_progress.chapters().filter(func(c):return c.id == "cockpit_pedals")[0]
	for step in chapter.steps.slice(first-1,last):
		game.manual_progress.pin(step.owner,step.page)
		await frames(3)
		print("PEDAL ",step.title)
		if not await page_built(step):return false
		expect(page_done(step.owner,step.page),step.title+" complete")
	return true

func knob_turned(command: String, title: String) -> bool:
	var entries: Array = tray.controls()
	expect(entries.size() == 1 and entries[0].action == command,title+" offers "+command)
	if entries.is_empty():return false
	var entry: Dictionary = entries[0]
	await aim(command,entry.point,front(station))
	expect(aimed("equipment","action",command),command+" at bench: "+told()+" "+shown())
	driver.tap(KEY_Z)
	await frames(3)
	expect(tray.ghost.is_visible_in_tree() and entry.node in game.manual_control_guidance.visible_controls,command+" control and ghost after Z")
	driver.click()
	await frames(1)
	for tick in 14:
		var event := InputEventMouseMotion.new()
		event.relative = (Vector2.RIGHT if command=="turn" else Vector2.DOWN)*10
		game.automation.send(event)
		await frames(1)
		if tick == 6:expect(tray.travel > 0 and tray.travel < 1 and glow(false),command+" moving with ghost "+str([tray.travel,tray.demand,tray.grip,game.desktop_input.dragging()]))
	if command=="slow":
		expect(tray.travel < .6,"second stroke metered")
		await frames(78)
	expect(glow(true),command+" reaches green at the stop: "+str(tray.travel))
	driver.click(MOUSE_BUTTON_LEFT,false,false)
	await frames(5)
	expect(tray.made.has(command),command+" worked")
	return tray.made.has(command)

func glow(ready: bool) -> bool:
	var color: Color = tray.ghost.material.get_shader_parameter("glow_color")
	return tray.ghost.is_visible_in_tree() and color.is_equal_approx(Tray.Target.GHOST_READY_COLOR if ready else Tray.Target.GHOST_COLOR)
