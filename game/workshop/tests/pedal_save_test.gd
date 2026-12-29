extends "res://tests/kit/pedal_input.gd"
## A partial stroke must not count. Load it into a fresh workshop and verify
## the outstanding stroke. The cue walk independently checks all page boundaries.
func run() -> void:
	await begin()
	var stages := Stages.new(game)
	var result: String = stages.supply_seat()
	expect(result == "" and game.model.assemblies.pilot_seat.location=="station:seat_floor","earlier work supplied: "+result)
	await supplied_to(3)
	game.manual_progress.pin(Tray.AIR,3)
	await frames(4)
	if await knob_turned("push","First puff") and await knob_turned("turn","First puff"):
		var point: Vector3 = tray.controls()[0].point
		await aim("metered push",point,front(station))
		driver.click()
		await frames(1)
		var motion := InputEventMouseMotion.new()
		motion.relative = Vector2.DOWN*72
		game.automation.send(motion)
		await frames(12)
		expect(tray.travel > 0 and tray.travel < 1 and glow(false),"piston partway in")
		path = "user://pedal-test-%d.json"%OS.get_process_id()
		game.save.path = path
		expect(game.save.save_now().is_empty(),"save during stroke")
		driver.click(MOUSE_BUTTON_LEFT,false,false)
		await frames(3)
		var loaded: Node = await Roundtrip.boot_isolated(self,path)
		expect(loaded.restored_save and loaded.model.assemblies.pilot_seat.location=="station:seat_floor","load the supplied work and both cylinders")
		var bench_test: Node = loaded.equipment.get_equipment("pedal_bench")
		expect(bench_test.made.keys()==["push","turn"] and bench_test.travel==0,"the screw stays in and an incomplete push resets")
		for chapter in loaded.manual_progress._data.chapters:
			if chapter.id == "cockpit_pedals":chapter.after = []
		loaded.manual_progress.pin(Tray.AIR,3)
		loaded.manual_progress.mark_dirty()
		await frames(5)
		expect(bench_test.ghost.is_visible_in_tree() and loaded.manual_control_guidance.outlines.any(func(o):return lit(o,bench_test._mesh(Tray.AIR,bench_test.rows.piston[0]))),"the rod and its destination glow on reload")
		loaded.get_parent().free()
		preload("res://scripts/workshop_save.gd").delete(path)
		expect(await knob_turned("slow","First puff"),"repeat the incomplete push")
	finish("PEDAL_SAVE")
