extends "res://tests/kit/leg_engine_bench.gd"
## A cockpit mount on its workbench stand by real input (tools/chest_mounts.py, mount_latch.gd):
## its base from the drawer, each piece from its own, everything clicked in from the floor in front
## of the stand without the mount being turned once, and the latch tried by hand.
const MOUNT = "chest_mount_1"
const SECOND = "chest_mount_2"
const Target = preload("res://scripts/rig_target.gd")
var latch: Node

func begin() -> void:
	started = Time.get_ticks_msec()
	adopt_mounts(await boot_workshop("foot"))
	work_on(MOUNT)
	await frames(12)

## The robot has work before the mounts; without it the manual gives their cues.
func adopt_mounts(workshop: Node) -> void:
	adopt(workshop)
	latch = game.equipment.get_equipment("mount_latch")
	for chapter in game.manual_progress._data.chapters:
		if chapter.id == "chest_mounts":chapter.after = []

func work_on(id: String) -> void:
	build = id
	station = game.runtime.definition(id).only_station
	bench = bench_of(station)

func pages() -> Array:return game.runtime.definition(build).manual

func supply_before(first: int) -> void:
	var result: String = game.automation.suspend_at_station(build,station)
	expect(result.is_empty(),"setup: "+build+" on its stand "+result)
	for page in pages().slice(0,first):Stages.new(game)._fill(build,page.slots)
	game.refresh_assembly_collision(build)
	await frames(30)

## The bare base out of its drawer in the parts hall and onto the stand.
func hung(id := MOUNT) -> bool:
	work_on(id)
	var drawer: Node3D = game.components.drawer_of(id)
	expect(drawer != null,id+": its base lies in a drawer")
	if drawer == null:return false
	var point: Vector3 = drawer.global_transform*Vector3(0,.02,.27)
	for reach in [1.2,.9,1.5]:
		var feet: Vector3 = point+drawer.global_basis.z*reach
		await aim("in the aisle, at the mount bases' drawer",point,Vector3(feet.x,.025,feet.z))
		if aimed("assembly","build",id):break
	expect(aimed("assembly","build",id),id+": the drawer offers the base: "+told()+" "+shown())
	driver.tap(KEY_E)
	await frames(6)
	expect(at(id) == "held","E takes it out: "+at(id)+" "+toast())
	return at(id) == "held" and await set_on_bench()

## Every place is seen as the mount hangs: nothing here asks for a turn.
func turned(_title: String) -> bool:return false

func fit_pages(first: int, last: int) -> bool:
	for i in range(first,last+1):
		var page: Dictionary = pages()[i]
		game.manual_progress.pin(build,i)
		await frames(3)
		print("MOUNT ",i," ",page.title)
		if not await fit_rows(page,page.objectives):return false
		expect(page_done(build,i),"page done: "+page.title)
	return true

func fit_rows(page: Dictionary, rows: Array) -> bool:
	for objective in rows:
		if objective.op == "operate":
			if not await tried(objective.command):return false
			continue
		var open: Array = objective.slots.duplicate()
		while not open.is_empty():
			if not await taken(open[0]):return false
			var sid := await fitted(open,page.title)
			if sid.is_empty():return false
			open.erase(sid)
	return true

func made(step: String) -> bool:return latch.mounts[build].made.has(step)

## The ghost of the move the manual asks for, amber on the way and green where letting go will do.
func shows(command: String, ready: bool) -> bool:
	var color: Color = latch.ghost.material.get_shader_parameter("glow_color")
	return latch.ghost.is_visible_in_tree() and game.manual_control_guidance.objective.get("command","") == command and color.is_equal_approx(Target.GHOST_READY_COLOR if ready else Target.GHOST_COLOR)

## The control `hand` of the latch under the crosshair, from the floor in front of the stand.
func at_hand(hand: String) -> bool:
	var action := hand+":"+build
	var seen: Array = []
	for x in [0.0,-.3,.3]:
		var entries: Array = latch.controls().filter(func(entry):return entry.action == action)
		if entries.is_empty():
			expect(false,hand+" is no control now: "+str(latch.controls().map(func(entry):return entry.action)));return false
		await aim("workbench, at the "+hand,entries[0].point,front(station,x))
		driver.look(latch.controls().filter(func(entry):return entry.action == action)[0].point)
		await frames(2)
		if aimed("equipment","action",action):return true
		seen.append(told())
	expect(false,hand+" is in sight and in reach from the floor: "+"; ".join(seen))
	return false

## One dragged stroke of `hand`, `share` of its whole way, let go at the end unless `hold`.
func stroke(hand: String, axis: Vector3, share := 1.3, hold := false) -> void:
	var view: Basis = game.camera.global_basis
	var way := Vector2(axis.dot(view.x),-axis.dot(view.y))
	way = way.normalized() if way.length() > .2 else Vector2.DOWN
	driver.click()
	await frames(1)
	for tick in 12:
		var event := InputEventMouseMotion.new()
		event.relative = way*share*{"ring":70.0,"stud":190.0,"lift":110.0}[hand]/12
		game.automation.send(event)
		await frames(1)
	if not hold:await let_go()

func let_go() -> void:
	driver.click(MOUSE_BUTTON_LEFT,false,false)
	await frames(40)

func out() -> Vector3:return game.runtime.node(build).global_basis.x

func tried(command: String) -> bool:
	expect(shows(command,false),command+": the next place shows")
	match command:
		"pull","free":
			if not await at_hand("pull"):return false
			expect(shown().contains("Pull ring") and key_line() == "Drag Pull",command+": the ring's prompt: "+shown().replace("\n"," | ")+" / "+key_line())
			await stroke("ring",out(),.5)
			expect(not made(command) and is_zero_approx(latch.mounts[build].pull),"half pulled, it springs back")
			await stroke("ring",out(),1.3,true)
			expect(shows(command,true),command+": green at the end of its way")
			await let_go()
			expect(latch.mounts[build].open and is_equal_approx(latch._out(build),1.0),"pulled out, the ring stays out")
		"push","shut":
			if not await at_hand("push"):return false
			expect(key_line() == "Drag Push",command+": the ring's prompt: "+key_line())
			await stroke("ring",-out())
			expect(not latch.mounts[build].open and is_zero_approx(latch._out(build)),"pushed, the springs shut it")
		"test":
			var up: Vector3 = game.runtime.node(build).global_basis.y
			if not await at_hand("press"):return false
			expect(shown().contains("Test stud") and key_line() == "Drag Press","the stud's prompt: "+shown().replace("\n"," | ")+" / "+key_line())
			driver.click();await frames(20)
			expect(latch.mounts[build].over == 1.0,"in the hand the stud comes over the mount")
			await let_go()
			await frames(30)
			expect(latch.mounts[build].over == 0.0,"let go, it goes back to its socket")
			if not await at_hand("press"):return false
			driver.click();await frames(20)
			var widest := 0.0
			for tick in 24:
				var view: Basis = game.camera.global_basis
				var event := InputEventMouseMotion.new()
				event.relative = Vector2(-up.dot(view.x),up.dot(view.y)).normalized()*190*1.2/24
				game.automation.send(event)
				await frames(1)
				widest = maxf(widest,latch._out(build))
			expect(widest > .5 and latch.mounts[build].caught,"the head pushes the jaws apart and they shut over it: %.2f"%widest)
			await let_go()
			expect(latch.mounts[build].caught and not made("test"),"caught, it stays in the mount")
			var ring: Array = latch.controls().filter(func(entry):return entry.action == "pull:"+build)
			await aim("workbench, at the ring too early",ring[0].point,front(station))
			expect(shown().contains("Lift the mount") and key_line() == "","the ring waits for the lift: "+shown().replace("\n"," | ")+" / "+key_line())
			await stroke("ring",out())
			expect(latch.mounts[build].caught and is_zero_approx(latch.mounts[build].pull) and shows("test",false),"and can't let the stud go before it is tried")
			if not await at_hand("lift"):return false
			expect(key_line() == "Drag Lift","the stud's prompt now lifts: "+key_line())
			var from: Vector3 = game.bodies[build].global_position
			var node: Vector3 = game.runtime.node(build).global_position
			await stroke("lift",up,1.3,true)
			expect(shows("test",true) and game.runtime.node(build).global_position.distance_to(node) > .045,"the mount comes up with the stud: %.3f"%game.runtime.node(build).global_position.distance_to(node))
			await let_go()
			expect(game.bodies[build].global_position.distance_to(from) < .001,"and hangs where it hung")
	expect(made(command),command+" is tried")
	return made(command)
