extends "res://tests/kit/leg_engine_bench.gd"
## Clamp bands on the two long holds. Real desktop inputs on the floor in
## front of a shelf or bench, staged between locations.
const BAND = "booster_band_1"
const SECOND = "booster_band_2"
const Target = preload("res://scripts/rig_target.gd")
var handle: Node

func begin() -> void:
	started = Time.get_ticks_msec()
	adopt_band(await boot_workshop("foot"))
	work_on(BAND)
	await frames(15)

func adopt_band(workshop: Node) -> void:
	adopt(workshop)
	handle = game.equipment.get_equipment("band_handle")
	for chapter in game.manual_progress._data.chapters:
		if chapter.id=="booster_bands":chapter.after=[]

func work_on(id: String) -> void:
	build = id
	station = game.runtime.definition(id).only_station
	bench = World.benches().filter(func(b):return b.get("span",{}).get("id","")==station)[0]

func hung(id := BAND) -> bool:
	work_on(id)
	var shelf: Node3D = game.bins["bp-301"]
	var point: Vector3 = game.bodies[id].global_transform*Vector3(.36,0,0)
	var feet: Vector3 = point+shelf.global_basis.z*1.28
	await aim("strap on the low shelf",point,Vector3(feet.x,.025,feet.z))
	expect(aimed("assembly","build",id),id+" bare strap is in reach: "+told()+" "+shown())
	if not aimed("assembly","build",id):return false
	driver.tap(KEY_E)
	await frames(6)
	expect(at(id)=="held","E lifts the bare strap: "+at(id))
	if id==BAND and at(id)=="held":
		# A dropped bare first strap still owns the first build. The second
		# cannot take its place while it lies in the aisle.
		driver.look_angles(PI)
		await caught_up(game.bodies[BAND])
		driver.tap(KEY_Q)
		await frames(65)
		driver.look(game.storage.aim_point(shelf))
		await frames(3)
		expect(at(id)=="loose" and aimed("bin","kind","bp-301"),"leave the first strap loose without taking the second build: "+told())
		await take_home(id)
	return at(id)=="held" and await set_on_bench()

func turned(_title: String) -> bool:
	var tries: int = moved.get("try",0)
	if tries>=3:return false
	moved["try"] = tries+1
	await turn(Vector2(PI/2,0))
	return true

func fit_pages(first: int, last: int) -> bool:
	for i in range(first,last+1):
		var page: Dictionary = game.runtime.definition(build).manual[i]
		print("BAND ",i," ",page.title)
		for objective in page.objectives:
			if objective.op != "fit":continue
			var open: Array = objective.slots.duplicate()
			while not open.is_empty():
				if not await taken(open[0]):return false
				moved["try"] = 0
				var sid := await fitted(open,page.title)
				if sid.is_empty():return false
				open.erase(sid)
				if moved["try"]>0:print("TILT ",sid," ",moved["try"])
		expect(page_done(build,i),"page complete "+page.title)
	return true

func supply_pages_before(first: int) -> void:
	var result: String = game.automation.suspend_at_station(build,station)
	expect(result.is_empty(),"stage "+build+" "+result)
	for i in first:Stages.new(game)._fill(build,game.runtime.definition(build).manual[i].slots)
	await frames(5)

func round_trip(resume := false) -> void:
	var filename := "user://band-%d.json"%OS.get_process_id()
	game.save.path = filename
	var error: String = game.save.save_now()
	var before: Dictionary = handle.capture()
	var loaded: Node = await Roundtrip.boot_isolated(self,filename)
	expect(error.is_empty() and loaded.restored_save and loaded.equipment.get_equipment("band_handle").capture()==before,"restore handle stops and angle: "+error)
	for id in [BAND,SECOND]:
		var earlier: Dictionary = game.model.assemblies[id]
		var after: Dictionary = loaded.model.assemblies[id]
		expect(after.location==earlier.location and after.slots==earlier.slots,id+" keeps the same supported pieces")
		if loaded.model.milestone(id,"ready"):await pinned(loaded,id)
	if resume:
		game.free()
		adopt_band(loaded)
		game.manual_progress.pin(build,4)
	else:loaded.get_parent().free()
	preload("res://scripts/workshop_save.gd").delete(filename)
	await frames(2)

func guide_at(owner: String, opening: bool, ready: bool) -> bool:
	var ghost: Node3D = handle.ghost
	var command := "open" if opening else "shut"
	var cue: Dictionary = game.manual_control_guidance.objective
	var color: Color = handle.ghost.material.get_shader_parameter("glow_color")
	return ghost.is_visible_in_tree() and ghost.get_child_count()==6 and cue.get("command","")==command and game.manual_progress.tracked().owner==owner and color.is_equal_approx(Target.GHOST_READY_COLOR if ready else Target.GHOST_COLOR)

func swing(opening: bool, partial := false, tracked := true, grip := -1) -> bool:
	var goal := 1.0 if opening else 0.0
	var action := "swing:"+build
	var selected := false
	var state: Dictionary = handle.bands[build]
	for i in 4:
		for entry in handle.controls():
			if entry.action!=action:continue
			if grip>=0 and entry.node!=handle._mesh(build,state.spec.groups["BP-311"][grip]):continue
			var feet := Vector3(entry.point.x,.025,float(bench.z1)+.6)
			await aim("at the clamp grip",entry.point,feet)
			if aimed("equipment","action",action) and target().node==entry.node:selected = true;break
		if selected:break
		await turn(Vector2(PI/2,0))
	expect(selected and game.player.is_on_floor() and game.automation.access_error().is_empty(),build+" grip from the floor at "+str(game.player.global_position)+": "+told()+" "+shown())
	if not selected:return false
	if tracked:expect(guide_at(build,opening,false),build+" shows the next stop before the drag")
	driver.click()
	await frames(1)
	for tick in (8 if partial else 80):
		if is_equal_approx(state.at,goal):break
		var knob: Node3D = handle._mesh(build,state.spec.groups["BP-311"].back())
		var pose: Transform3D = game.bodies[build].global_transform
		var side := pose.basis.y.cross((knob.global_position-pose*AssemblyRuntime.vec(state.spec.pivot)).normalized())
		var view: Basis = game.camera.global_basis
		var delta := Vector2(side.dot(view.x),-side.dot(view.y))
		if absf(side.dot(view.z))>.9:delta = Vector2.RIGHT
		var event := InputEventMouseMotion.new()
		event.relative = delta.normalized()*(25 if opening else -25)
		game.automation.send(event)
		await frames(1)
	if tracked:
		var expected := guide_at(build,opening,not partial)
		expect(expected,build+" shows green only at the stop while held, before advancing")
		if not partial:
			var ghost: Node3D = handle.ghost
			var i := 0
			for family in ["BP-309","BP-311","BP-306","BP-307"]:
				for sid in state.spec.groups[family]:
					expect(ghost.get_child(i).global_transform.is_equal_approx(handle._mesh(build,sid).global_transform),sid+" meets the stop")
					i += 1
	var prior: float = state.at
	driver.click(MOUSE_BUTTON_LEFT,false,false)
	await frames(3)
	if partial:
		expect(state.at>0.0 and state.at<1.0 and state.at==prior and state.made.is_empty() and guide_at(build,opening,false),"release partway without completing the stroke "+str(state.at))
		return state.at>0.0 and state.at<1.0
	if tracked:expect(guide_at(build,false,false) if opening else not handle.ghost.visible,"release at the stop advances "+build)
	expect(is_equal_approx(state.at,goal),"drag the grips to "+str(goal)+": "+str(state.at)+" "+shown())
	return is_equal_approx(state.at,goal)

func pinned(workshop: Node, owner: String) -> void:
	var batch: Node = workshop.bodies[owner].get_meta("assembly_render_group")
	for i in 180:
		if not batch.busy():break
		await frames(1)
	# A closed assembly has a single proxy per layer and shadow mode.
	# Pocket hardware that does not cast shadows stays out of the shadow pass.
	var expected := {}
	var body: Node = workshop.bodies[owner]
	for piece in body.get_children():
		if piece.has_meta("slot_id") and piece.get_meta("slot_id") != workshop.runtime.definition(owner).root_slot:
			var key := "merge=band:%s:%s:0"%[piece.get_meta("unbatched_layers"),piece.cast_shadow]
			expected.get_or_add(key,[]).append(piece)
	var members := 0
	for key in batch.groups:
		var group: Dictionary = batch.groups[key]
		if is_instance_valid(group.proxy) and group.pieces == expected.get(key,[]):members += group.pieces.size()
	expect(members==52 and batch.groups.size()==expected.size(),owner+" batches all 52 fitted pieces by layer and shadow mode: "+str(members)+" "+str(batch.groups.keys()))
