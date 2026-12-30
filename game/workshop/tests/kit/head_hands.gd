extends "res://tests/kit/leg_engine_bench.gd"
## Real E, click, hold and circular drags. Only the walk between the aisle
## and a free floor position is staged. Earlier pages are supplied.
const Cue = preload("res://tests/kit/cue_walk.gd")
var machine: Node
var survey: RefCounted

func section(first: int, end: int, fixture := "", split := 0, start_row := 0, end_row := 9999, last := 0) -> void:
	started = Time.get_ticks_msec()
	var base := 52 if first>=52 else 42 if first>=42 else 22 if first>=22 else 9 if first>=9 else 0
	var prepared: Node = null
	if not fixture.is_empty():prepared = await boot_fixture(fixture)
	if prepared:
		adopt(prepared)
		base = first
	else:
		adopt(await boot_workshop("head_bridge" if base==52 else "head_skull" if base==42 else "head_arms" if base==22 else "head_signals" if base==9 else "head_frame"))
	build = "head_frame"
	machine = game.equipment.get_equipment("head_hoist")
	survey = Cue.new(game)
	var error := Stages.new(game)._supply_stand(base,first)
	expect(error.is_empty(),"Setup "+error)
	await frames(3)
	for index in range(first,end):
		var page: Dictionary = game.runtime.definition(build).manual[index]
		print("PAGE ",index+1," ",page.title)
		# Split between complete rows so a held sweep or drag stays intact.
		# Supply the other rows just as the picker does for earlier pages.
		for i in mini(page.objectives.size(),end_row):
			var objective: Dictionary=page.objectives[i]
			var part := "first" if i<split else "middle" if i<last else "last"
			if i<start_row or split and not test_part(part):
				if objective.op=="fit":Stages.new(game)._fill(build,objective.slots)
				else:
					expect(machine.pending()==objective.command,"Supply "+objective.command)
					machine.work(build,objective.command)
				await frames(2)
				continue
			if objective.op=="operate":
				if machine.feed<1:
					if objective.command=="shell_102_l":await save_transfer()
					# Step the automatic return, pickup, roll, crossing and handoff.
					for tick in 16:
						if machine.feed>=1:break
						expect(machine.controls().is_empty(),"No grip during transfer")
						machine.physics(.2)
					await frames(2)
					expect(machine.feed==1,"Load offered after travel "+objective.command)
				if not await stroke(objective.command):return
			elif not await row_of_parts(objective.slots):return
		await frames(2)
		if end_row<page.objectives.size():
			var state: Dictionary = game.manual_progress.evaluation(build,index)
			expect(state.current==end_row,page.title+" reaches the second half")
		else:expect(page_done(build,index),page.title+" finished")
	expect(game.model.integrity_errors().is_empty(),"Every piece accounted for")

func aim(label: String, point: Vector3, feet: Vector3) -> void:
	await driver.stage_aim(label,point,feet,2)
	driver.look(point)

func sight(point: Vector3, field: String, value: String) -> bool:
	if await from_floor(point,field,value):return true
	if point.y>1.65 or not game.desktop_input._sweep.is_empty():return false
	driver.tap(KEY_C)
	await frames(18)
	return await from_floor(point,field,value)

func from_floor(point: Vector3, field: String, value: String) -> bool:
	var eyes: Array = survey._stands(point)
	if field=="sid" and not game.desktop_input._sweep.is_empty():
		driver.look(point)
		if filled(build,value):return true
	eyes.sort_custom(func(a,b):return a.distance_squared_to(game.camera.global_position)<b.distance_squared_to(game.camera.global_position))
	for eye in eyes:
		if eye.y>1.7:continue
		driver.stage_pose("floor by the head",eye-Vector3.UP*1.60)
		driver.look(point)
		if field=="sid" and filled(build,value):return true
		if game.target.get(field)!=value:continue
		if field=="sid":
			if not game.components.access(false).is_empty():continue
			if not is_instance_valid(game.components.held_body):return true
			await frames(1)
			await bring_carried()
			driver.look(point)
			if game.target.get(field)!=value or not game.components.access().is_empty():continue
		else:
			if not machine.action_error(value).is_empty() or not game.targeting.control_accessible(machine.controls()[0]):continue
		return true
	return false

func row_of_parts(ids: Array) -> bool:
	var owner: String = game.model.slot_definition(build,ids[0]).get("assembly","")
	if not owner.is_empty():return await carry_instrument(owner,ids[0])
	var held := false
	for sid in ids:
		if not held:
			await stand_up()
			if not await taken(sid):return false
		if held and filled(build,sid):continue
		var ok := await sight(game.components.slot_point(build,sid),"sid",sid)
		if not ok:
			expect(false,"Aim "+sid+" "+told()+" "+toast())
			return false
		if not held:
			driver.click()
			held = game.model.slot_definition(build,sid).has("sweep")
			if not held:driver.click(MOUSE_BUTTON_LEFT,false,false)
		await frames(2)
		expect(filled(build,sid),"Seat "+sid+" "+toast())
		if not filled(build,sid):return false
	if held:driver.click(MOUSE_BUTTON_LEFT,false,false)
	if game.model.selected_kind()!="":driver.tap(KEY_B)
	return true

func save_transfer() -> void:
	for tick in 120:
		if machine.feed>=.56:break
		await frames(1)
	var uid: String = machine.strokes.shell_102_l.load
	var before: Transform3D = machine.loose[uid].transform
	var hook: Transform3D = machine.block.transform
	expect(machine.feed<.75 and machine.controls().is_empty() and machine.shelf_uid==uid,"No grip or index during crossing")
	var slot := preload("res://scripts/workshop_save.gd").new(game,path)
	var error := slot.write(game.save.snapshot())
	await frames(6)
	expect(not machine.loose[uid].transform.is_equal_approx(before),"Guard travels during feed")
	expect(error.is_empty() and slot.load_saved(),"Load during automatic feed "+error)
	preload("res://scripts/workshop_save.gd").delete(path)
	expect(machine.loose[uid].transform.is_equal_approx(before) and machine.block.transform.is_equal_approx(hook) and machine.controls().is_empty(),"Restore moving guard and hook")

func stroke(cmd: String) -> bool:
	var entries: Array = machine.controls()
	var ok: bool = machine.pending()==cmd and not entries.is_empty() and await sight(entries[0].point,"action",entries[0].action)
	expect(ok,"Aim "+cmd+" "+told())
	if not ok:return false
	driver.click()
	await frames(1)
	if machine.direction(cmd)==Vector3.ZERO:
		# Begin with a short arc so even the quarter-turn catches
		# are saved and gripped again before reaching the stop.
		if cmd in ["lock_left","lock_right"]:await driver.circle(.0625,85,48)
		else:await driver.circle(.125,85,16)
		if not await regrip(cmd,entries[0].action):return false
		await driver.circle(machine.turns_needed(cmd)+.15,85,16)
	else:
		for i in 5:
			var event := InputEventMouseMotion.new()
			event.relative = machine.screen_axis(cmd)*21
			game.automation.send(event)
			await frames(1)
			if i==1:
				if not await regrip(cmd,entries[0].action):return false
	await frames(2)
	driver.click(MOUSE_BUTTON_LEFT,false,false)
	await frames(3)
	if cmd=="spin":
		expect(machine.coast>0,"Rotor runs on after release")
		while machine.coast>0:await frames(1)
	expect(machine.made.has(cmd),"Drag "+cmd+" "+str(machine.amount))
	return machine.made.has(cmd)

func regrip(cmd: String, action: String) -> bool:
	game._update_target()
	expect(game.target.get("action")==action and game.hud.target_panel.visible,"Keep the prompt during "+cmd)
	var snapshot: Dictionary = game.save.snapshot()
	var saved: Dictionary = JSON.parse_string(JSON.stringify(snapshot.equipment.head_hoist))
	expect(saved.amount>0 and saved.amount<1 and game.save._check(snapshot).is_empty(),"Save during "+cmd)
	driver.click(MOUSE_BUTTON_LEFT,false,false)
	await frames(2)
	var at: Vector3 = machine.controls()[0].point
	var hook: Transform3D = machine.block.global_transform
	var slot := preload("res://scripts/workshop_save.gd").new(game,path)
	var write_error := slot.write(snapshot)
	# Force the mechanism away from the saved pose before reloading.
	machine.amount = 0
	machine.show_motion()
	var restored := write_error.is_empty() and slot.load_saved()
	preload("res://scripts/workshop_save.gd").delete(path)
	expect(restored and machine.block.global_transform.is_equal_approx(hook),"Restore hook "+cmd+" "+write_error)
	if not restored:return false
	expect(machine.validate(saved,game.model).is_empty() and machine.controls()[0].point.is_equal_approx(at),"Restore grip "+cmd)
	if not await sight(at,"action",action):
		expect(false,"Grip again "+cmd)
		return false
	driver.click()
	await frames(1)
	return true

func carry_instrument(owner: String, sid: String) -> bool:
	await stand_up()
	var body: Node3D = game.bodies[owner]
	var point: Vector3 = body.global_transform*SolidHandling.bounds(body).get_center()
	for side in [1,-1]:
		await aim("Aisle six, at the instrument deck",point,Vector3(point.x+side*1.25,.025,point.z))
		if aimed("assembly","build",owner):break
	expect(aimed("assembly","build",owner),"Take "+owner+" "+told())
	driver.tap(KEY_E)
	await frames(4)
	expect(game.held_build()==owner,"Carry "+owner)
	if game.held_build()!=owner:return false
	point = game.mount_point(sid,build,owner)
	for eye in survey._stands(point):
		if eye.y>1.7:continue
		driver.stage_pose("Head bench",eye-Vector3.UP*1.60)
		driver.look(point)
		if game.target.get("mount")!=sid:continue
		await caught_up(body)
		driver.look(point)
		if not game.targeting.access(game.targeting.target_receivers()).is_empty():continue
		click()
		await frames(4)
		if at(owner)=="parent":break
	expect(at(owner)=="parent","Seat "+owner+" "+told()+" "+toast())
	return at(owner)=="parent"
