extends "res://tests/eye_bench_test.gd"

func run() -> void:
	await section(0,0)

func section(first: int, last: int) -> void:
	started = Time.get_ticks_msec()
	adopt(await boot_workshop("arm_finger"))
	expect(game.equipment.get_equipment("range_drive").stored(),"Finder on its shelf")
	game.manual_progress.pin("arm_finger",first)
	work_on("arm_finger")
	station = game.manual_placement_guidance._free_station(build)
	bench = bench_of(station)
	latch = game.equipment.get_equipment("finger_drive")
	await frames(4)
	if first>0:await supply_bench_pages(first)
	elif not await hung(build):
		finish("FINGER")
		return
	for i in range(first,last+1):
		if not await fit_pages(i,i):break
		if i==(first+last)/2:await reload_page(i)
		if i==10:
			expect(latch.stored(),"Stored after loading")
			var body: Node3D = game.bodies[build]
			var point: Vector3 = body.global_transform*SolidHandling.bounds(body).get_center()
			await aim("at the finger deck",point,Vector3(point.x+1.2,.025,point.z))
			driver.tap(KEY_E)
			await frames(4)
			expect(game.held_build()==build,"Carry the finger again")
	finish("FINGER")

func set_on_bench() -> bool:
	station = game.manual_placement_guidance._free_station(build)
	bench = bench_of(station)
	return await super()

func reload_page(i: int) -> void:
	await restore_drive()
	expect(game.restored_save and page_done(build,i),"Restore "+pages()[i].title)

func restore_drive() -> void:
	game.save.path = path
	expect(game.save.save_now().is_empty(),"Save finger work")
	game.free()
	await frames(1)
	adopt(instantiate_workshop(self,{"save_path":path}))
	await frames(8)
	game.set_paused(false)
	latch = game.equipment.get_equipment("finger_drive")
	preload("res://scripts/workshop_save.gd").delete(path)

func tried(command: String) -> bool:
	await frames(4)
	if command=="shelve":
		if not await grasped():return false
		if not await put_away(build):return false
		expect(latch.stored() and work.work_on(station)=="","The curled finger leaves its stand free")
		return latch.stored()
	if command=="curl" and is_zero_approx(latch.bend()):
		await pose_to(station,Basis(Vector3.RIGHT,PI/2))
		expect(latch._needs_roll() and not latch.arrows.visible and latch.manual_control_entries({"command":command}).is_empty(),"Turn before winding a vertical finger")
	if command in latch.WIND:await pose_to(station,Basis.IDENTITY)
	if not await at_hand(command):return false
	if command in latch.WIND:
		for part in [latch.crank,latch.socket,latch.handle]:
			driver.look(part.global_position)
			await frames(2)
			expect(aimed("equipment","action",command+":"+build) and target().label=="Crank","Take the crank at "+str(part.global_position)+" "+told())
	expect(latch.arrows.visible,command+" direction before touching")
	var verb: String = {"thread":"Pull","tip":"Spin","middle":"Spin","base":"Spin"}.get(command,command.capitalize())
	expect(target().get("drag_verb",command.capitalize())==verb,command+" is offered as "+verb)
	if command=="tip":
		var item: String = game.model.uids_of("ar-555","bin")[0]
		expect(game.model.carry_item(item).is_empty(),"Hold the foot")
		await frames(2)
		expect(latch.action_error(command+":"+build)=="Hands full" and not latch.arrows.visible and latch.manual_control_entries({"command":command}).is_empty(),"No glow with hands full")
		game.model.release_item("bin")
		await frames(2)
	driver.click()
	await frames(2)
	var clicks := 0
	for tick in 120:
		var event := InputEventMouseMotion.new()
		event.relative = Vector2.RIGHT.rotated(tick*PI/8*latch.winding_sign(command))*12
		if command=="thread":event.relative = latch.screen_axis(command)*8
		game.automation.send(event)
		await frames(1)
		if command=="thread" and latch.detents>clicks:
			expect(latch.detents==clicks+1,"Lead stops at clip "+str(clicks+1))
			clicks = latch.detents
		if latch.amount>.35 and not moved.has(command):
			moved[command] = true
			await let_go()
			var position: float = latch.amount
			expect(position>.3 and position<.99,command+" holds between stops")
			await restore_drive()
			expect(game.restored_save and latch.pending()==command and is_equal_approx(latch.amount,position),command+" holds after reload")
			if not await at_hand(command):return false
			driver.click()
			await frames(2)
		if latch.amount>=1:break
	expect(latch.amount>=1,command+" reaches stop")
	if command=="thread":expect(latch.detents==3,"Three motor clips")
	check_solids()
	await let_go()
	expect(latch.made.has(command),command+" by hand")
	return latch.made.has(command)

func taken(sid: String) -> bool:
	for page in pages():
		if page.slots.has(sid):moved.erase(page.title)
	var part: Dictionary = latch.records[sid]
	if part.family in ["AR-551","AR-552","AR-553","AR-554","H-08050","AR-556","R-32"]:
		var way: Array = preload("res://scripts/core_parts.gd").data(latch.Core.FINGER).ways[sid][0]
		await pose_to(station,Basis(Vector3.RIGHT,PI/2 if way[2]>0 else -PI/2))
	return await super(sid)

func turned(title: String) -> bool:
	# Try the full set of rolls for this part even if an earlier one on
	# the same page also needed turning.
	var angles := [0.0,PI,PI/2,-PI/2]
	while moved.get(title,0)<angles.size():
		var index: int = moved.get(title,0)
		moved[title] = index+1
		var roll := Basis(Vector3.RIGHT,angles[index])
		if work.stands[station].pose.is_equal_approx(roll):continue
		await pose_to(station,roll)
		return true
	return false
