extends "res://tests/kit/leg_engine_bench.gd"
## Take each loose piece from its home and work from the front of the benches.
func work_on(id: String) -> void:
	build = id
	station = game.runtime.definition(id).only_station
	bench = bench_of(station)

func steps() -> Array:
	return game.manual_progress.chapters().filter(func(c):return c.id=="cockpit_seat")[0].steps

func hung(id := BUILD) -> bool:
	var drawer: Node3D = game.components.drawer_of(id)
	if drawer == null:return await super(id)
	var point: Vector3 = drawer.global_transform*Vector3(0,.02,.27)
	var feet: Vector3 = point+drawer.global_basis.z*1.2
	await aim("at the drawer",point,Vector3(feet.x,.025,feet.z))
	expect(aimed("assembly","build",id),"drawer offers "+id+": "+told())
	driver.tap(KEY_E)
	await frames(5)
	return at(id)=="held" and await set_on_bench()

func carried_over(sid: String) -> bool:
	var parent := build
	work_on(sid)
	var lifted := await grasped()
	work_on(parent)
	return lifted

func exercise(first: int, last: int) -> void:
	started = Time.get_ticks_msec()
	adopt(await boot_workshop("foot"))
	for chapter in game.manual_progress._data.chapters:
		if chapter.id == "cockpit_seat":chapter.after = []
	await frames(8)
	for n in last:
		var step: Dictionary = steps()[n]
		work_on(step.owner)
		print("SEAT ",n+1," ",step.definition.title)
		if n+1 < first:
			if at(build)=="loose":
				var error: String = game.automation.suspend_at_station(build,station)
				expect(error.is_empty(),error)
			for obj in step.definition.objectives:
				match obj.op:
					"seat":
						var error: String = Stages.new(game)._mount_cylinder(obj.slot,build,obj.slot)
						expect(error.is_empty(),error)
					"fit":Stages.new(game)._fill(build,obj.slots)
					"operate":game.equipment.get_equipment("seat_work").work(build,obj.command)
			game.refresh_assembly_collision(build)
			continue
		await frames(5)
		game.manual_progress.pin(build,step.page)
		if at(build)=="loose" and not await hung(build):
			expect(false,"hang "+build+" "+told());break
		if not await hand_page(step):break
		expect(page_done(build,step.page),"page done "+step.definition.title)
	finish("SEAT_BENCH")

func hand_page(step: Dictionary) -> bool:
	var title: String = step.definition.title
	if title=="Pan crossbar":await pose_to(station,Basis(Vector3.RIGHT,-PI/2))
	if title=="Webbing":await pose_to(station,Basis.IDENTITY)
	for obj in step.definition.objectives:
		match obj.op:
			"seat":
				if not await carried_over(obj.slot) or (await fitted([obj.slot],title)).is_empty():return false
			"fit":
				var open: Array = obj.slots.duplicate()
				while not open.is_empty():
					if not await taken(open[0]):return false
					var sid := await fitted(open,title)
					if sid.is_empty():return false
					open.erase(sid)
			"operate":
				if not await gesture(obj.command):return false
				if obj.command in ["lugs_0","clicks_0"]:
					driver.tap(KEY_Z)
					await frames(4)
					if not await gesture(obj.command):return false
	return true

func aim(label: String, point: Vector3, feet: Vector3) -> void:
	await driver.stage_aim(label,point,feet,2)
	driver.look(point)
	await bring_carried()
	game.automation.refresh_target()

func gesture(command: String) -> bool:
	var hand: Node = game.equipment.get_equipment("seat_work")
	await frames(3)
	var entries: Array = hand.controls()
	expect(not entries.is_empty() and hand.ghost.is_visible_in_tree(),"lit "+command+" "+str(hand._active()))
	if entries.is_empty():return false
	var entry: Dictionary = entries[0]
	for dx in [0.0,.48,-.48]:
		await aim(command,entry.point,front(station,entry.point.x-game.stations[station].global_position.x+dx))
		if aimed("equipment","action",command):break
	expect(aimed("equipment","action",command),"on "+command+" "+told())
	var spin: bool = hand.moves[command].action in ["wind","quarter","thread"]
	if spin:driver.key(KEY_E)
	else:driver.click()
	await frames(1)
	for tick in 14:
		var event := InputEventMouseMotion.new()
		match hand.moves[command].action:
			"wind","quarter","thread":event.relative = Vector2.RIGHT.rotated(tick*.55)*15
			"tap":event.relative = Vector2.DOWN*9
			"stretch":event.relative = Vector2.RIGHT*12
			"lift":event.relative = Vector2.UP*6
			"push":event.relative = Vector2.UP*14
			"slow":event.relative = Vector2.UP*9
			"jerk":event.relative = Vector2.UP*45
		game.automation.send(event)
		if tick==3:
			await frames(1)
			expect(hand.ghost.is_visible_in_tree(),"in motion "+command)
	await frames(1)
	expect(hand.ghost.material.get_shader_parameter("glow_color")==hand.Target.GHOST_READY_COLOR,"green "+command)
	if spin:driver.key(KEY_E,false)
	else:driver.click(MOUSE_BUTTON_LEFT,false,false)
	await frames(4)
	expect(hand.done.has(command),"completed "+command+" "+told())
	return hand.done.has(command)
