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
	adopt(await boot_workshop("cockpit_seat"))
	await frames(8)
	if first>1:
		var error := Stages.new(game).supply_seat(first-1)
		expect(error.is_empty(),"setup: "+error)
		await frames(4)
	for n in range(first-1,last):
		var step: Dictionary = steps()[n]
		work_on(step.owner)
		print("SEAT ",n+1," ",step.definition.title)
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
	if title=="Headrest blocks":await pose_to(station,Basis(Vector3.UP,PI))
	if title=="Webbing":await pose_to(station,Basis.IDENTITY)
	for obj in step.definition.objectives:
		match obj.op:
			"seat":
				if not await carried_over(obj.slot) or (await fitted([obj.slot],title)).is_empty():return false
			"fit":
				if obj.slots[0]=="CH-736__001":await pose_to(station,Basis.IDENTITY)
				if obj.slots[0]=="CH-743__001":await pose_to(station,Basis(Vector3.UP,PI))
				var open: Array = obj.slots.duplicate()
				while not open.is_empty():
					if not await taken(open[0]):return false
					var sid := await fitted(open,title)
					if sid.is_empty():return false
					open.erase(sid)
					if build=="dock_wide":open=open.filter(func(slot):return not filled(build,slot))
			"operate":
				if obj.command=="floor":
					if not await carry_finished("seat_floor",Vector3.BACK*1.35):return false
					continue
				if not await gesture(obj.command):return false
	return true

func aim(label: String, point: Vector3, feet: Vector3) -> void:
	await driver.stage_aim(label,point,feet,2)
	driver.look(point)
	await bring_carried()
	game.automation.refresh_target()

func gesture(command: String) -> bool:
	if command=="test_shutter":await pose_to(station,Basis(Vector3.RIGHT,PI/2))
	var hand: Node = game.equipment.get_equipment("seat_work")
	await frames(3)
	var entries: Array = hand.controls()
	expect(not entries.is_empty(),"offered "+command+" "+str(hand._active()))
	if entries.is_empty():return false
	var entry: Dictionary = entries[0]
	for dx in [0.0,.48,-.48]:
		await aim(command,entry.point,front(station,entry.point.x-game.stations[station].global_position.x+dx))
		if aimed("equipment","action",command):break
	await frames(2)
	expect(hand.ghost.is_visible_in_tree(),"lit "+command)
	expect(aimed("equipment","action",command),"on "+command+" "+told())
	expect(hand.hand_arrows!=null and hand.hand_arrows.is_visible_in_tree() and hand.hand_arrows.get_child_count()==3,"direction shown before "+command)
	# A jerk must never pass the free-running test, or a gentle pull the lock test.
	if command=="tug_0":
		check_full_hands(hand,command)
		await frames(4)
	if hand.moves[command].action in ["slow","jerk"]:
		driver.click()
		await frames(1)
		for tick in 13:
			var wrong := InputEventMouseMotion.new()
			wrong.relative = Vector2.UP*(40 if hand.moves[command].action=="slow" else 9)
			game.automation.send(wrong)
		await frames(1)
		driver.click(MOUSE_BUTTON_LEFT,false,false)
		await frames(4)
		expect(not hand.done.has(command) and hand.ghost.is_visible_in_tree(),"wrong pull keeps the cue "+command)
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
			"lower":event.relative = Vector2.DOWN*12
			"lift":event.relative = Vector2.UP*6
			"press":event.relative = Vector2.UP*11
			"push":event.relative = Vector2.UP*14
			"slow":event.relative = Vector2.UP*9
			"jerk":event.relative = Vector2.UP*45
		game.automation.send(event)
		if tick==3:
			await frames(1)
			expect(hand.ghost.is_visible_in_tree(),"in motion "+command)
	await frames(1)
	expect(hand.ghost.material.get_shader_parameter("glow_color")==hand.Target.GHOST_READY_COLOR,"green "+command)
	if command=="test_shutter":
		var eye: Node3D=hand._mesh(build,"CH-174__001")
		var contact: Node3D=hand._mesh(build,"CH-177__001")
		var rest: Transform3D=game.runtime.local_slot_pose(build,"CH-174__001",false)
		var pin: Transform3D=game.runtime.local_slot_pose(build,"CH-177__001",false)
		expect(is_equal_approx(rest.origin.z-eye.position.z,.065) and is_equal_approx(eye.basis.x.angle_to(rest.basis.x),PI/8),"65 mm and a 22.5 degree turn")
		expect(is_equal_approx(pin.origin.z-contact.position.z,.020),"20 mm contact travel")
	if spin:driver.key(KEY_E,false)
	else:driver.click(MOUSE_BUTTON_LEFT,false,false)
	await frames(4)
	if command=="test_shutter":
		for sid in ["CH-174__001","CH-177__001","CH-175__001","D-08020__CH001"]:
			expect(hand._mesh(build,sid).transform.is_equal_approx(game.runtime.local_slot_pose(build,sid,false)),sid+" returns on release")
	expect(hand.done.has(command),"completed "+command+" "+told())
	return hand.done.has(command)
