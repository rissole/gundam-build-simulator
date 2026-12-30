extends "res://tests/core_shell_input_test.gd"
## Continue the real shell chapter from its rims. Each case starts at the
## preceding page boundary and uses the same pickup, stand and rig input.
const Stages = preload("res://scripts/build_stages.gd")

func run() -> void:
	await section(3,3)
	finish("CORE_NOSE_INPUT")

func floors(point: Vector3) -> Array:
	var places := super.floors(point)
	# The rear rim screws are recessed inside the ring. Stand behind
	# the rig and look into the well, as for the door.
	if point.z > 13.85:
		for x in [3.25,3.6,2.9]:
			for z in [15.35,15.8,16.05]:places.push_front(Vector3(x,.05,z))
	return places

func section(first: int, last: int) -> void:
	started = Time.get_ticks_msec()
	adopt(await boot_workshop("core_shell"))
	saddles = game.equipment.get_equipment("core_saddles")
	supports = game.equipment.get_equipment("module_supports")
	var stages := Stages.new(game)
	var error: String = stages.command(supports,"template:core")
	if error.is_empty():error = game.automation.suspend_at_station(SHELL,Saddles.RIG)
	if error.is_empty():error = stages.finish_core_shell(first)
	expect(error.is_empty(),"the rig reaches the previous page: "+error)
	if not error.is_empty():return
	await frames(12)
	for page in range(first,last+1):
		var children := []
		for sid in page_slots(SHELL,page):
			if not game.model.slot_definition(SHELL,sid).has("assembly"):continue
			var id: String = "core_"+sid
			var station: String = "bench_1_span" if game.runtime.definition(id).get("bench_span",false) else Stages.CORE_STANDS[children.size()]
			children.append(id)
			await take_from_rack(id)
			if at(id)!="held":return
			await hang(id,station)
			if at(id)!="station:"+station:return
			var manual: Array=game.runtime.definition(id).manual
			for step in manual:
				if manual.find(step)<2 and not test_part("bench"):
					Staging.fill(game,id,step.slots)
					continue
				if manual.find(step)>=2 and not test_part("rig"):return
				for part in step.slots:
					await fit(id,part)
					if not filled(id,part):return
			if not test_part("rig"):return
			expect(game.model.milestone(id,"ready"),id+" is complete on the stand")
		for sid in page_slots(SHELL,page):
			stand = Vector3.ZERO
			if game.model.slot_definition(SHELL,sid).has("assembly"):
				await carry_to_rig(sid)
			else:await put(SHELL,sid)
			if not filled(SHELL,sid):return
		expect(page_done(SHELL,page),"the manual closes "+game.runtime.definition(SHELL).manual[page].title)
	await saved("after "+game.runtime.definition(SHELL).manual[last].title)

func carry_to_rig(sid: String) -> void:
	var id := "core_"+sid
	if at(id)=="loose":await take_from_rack(id)
	else:await lift(id)
	expect(at(id)=="held",id+" comes into the hands")
	if at(id)!="held":return
	if sid == "nose":
		# Save in transit. The normal hand rule returns carried work to
		# its pad, still complete, with the same seat left to do.
		var expected := RoundTrip.state(game)
		expected.poses[id] = Rack.pose(game,id)
		await saved("carrying the nose")
		game.save.place_builds()
		await frames(5)
		var restored := RoundTrip.state(game)
		restored.poses[id] = game.bodies[id].global_transform
		var differences := RoundTrip.differences(expected,restored)
		expect(differences.is_empty(),"the carried build lands on its pad and the rest stays put "+str(differences).left(200))
		expect(Rack.holds(game,id) and game.model.milestone(id,"ready") and not filled(SHELL,sid),"the built nose returns to the rack and its seat stays open")
		await take_from_rack(id)
		if at(id)!="held":return
	var lit := await cue()
	for wait in 60:
		if lit.place.any(func(row):return row.get("sid","")==sid):break
		lit = await cue()
	expect(lit.place.any(func(row):return row.get("sid","")==sid),sid+" glows while carried")
	var seen := await aim_from_floor("at "+sid,func():return game.components.slot_point(SHELL,sid),func():
		return target().get("type","")=="mount" and target().get("mount","")==sid and game.automation.access_error().is_empty())
	expect(seen,sid+" in reach from the floor "+shown())
	if not seen:return
	await caught_up(game.bodies[id])
	click()
	await frames(5)
	expect(game.model.assemblies[id].parent==SHELL and filled(SHELL,sid),id+" seats on the shell "+toast())
