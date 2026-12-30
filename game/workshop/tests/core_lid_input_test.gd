extends "res://tests/core_door_input_test.gd"
## The lid on the real near panel, from the bench through the hook test.
func first_page() -> int:return 0
func last_page() -> int:return 1

func run() -> void:
	started = Time.get_ticks_msec()
	adopt(await boot_workshop("core_close"))
	saddles = game.equipment.get_equipment("core_saddles")
	controls = game.equipment.get_equipment("core_controls")
	var error := Stages.new(game).finish_lid(20)
	expect(error.is_empty(),"the near panel is bolted on "+error)
	if error.is_empty():await lid()
	finish("CORE_LID_INPUT_"+str(first_page()))

func lid() -> void:
	var id := "core_lid"
	await frames(8)
	var pages: Array = game.runtime.definition(id).manual
	if first_page()==0:
		await take_from_rack(id)
		if at(id)!="held":return
		await hang(id,"bench_1_span")
	else:
		var error: String = game.automation.suspend_at_station(id,"bench_1_span")
		expect(error.is_empty(),"hang the lid "+error)
		var prior := []
		for i in first_page():prior.append_array(pages[i].slots)
		Staging.fill(game,id,prior)
		controls.finish("core_lid:flick.PC-234__001")
		await frames(6)
	if at(id)!="station:bench_1_span":return
	for step in pages.slice(first_page(),last_page()+1):
		for part in step.slots:
			await fit(id,part)
			if not filled(id,part):return
		if step.title=="First catch":
			if not await take_control("flick",[front("bench_1_span"),front("bench_1_span",.55),front("bench_1_span",-.55)]):return
			await move_hand(Vector2(0,42))
			await release_hand()
			await saved("first hook halfway")
			if not await take_control("flick",[front("bench_1_span"),front("bench_1_span",.55),front("bench_1_span",-.55)]):return
			await move_hand(Vector2(0,55))
			await release_hand()
	if last_page()<3:
		expect(page_done(id,last_page()),"lid page complete")
		return
	stand = Vector3.ZERO
	await carry_to_rig("lid")
	if not filled(SHELL,"lid"):return
	var seat: Transform3D = game.runtime.local_slot_pose(SHELL,"lid",false)
	expect(is_equal_approx(game.bodies[id].transform.origin.y-seat.origin.y,.06),"the lid stands six centimetres proud")
	expect(game.manual_control_guidance.asked_entries().any(func(e):return e.action=="kit:bar"),"the bar lights")
