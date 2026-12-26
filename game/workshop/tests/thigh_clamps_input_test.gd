extends "res://tests/line_couplings_input_test.gd"
## V08. Take the two side blocks from their drawers, walk up the
## inner stair and fit each block and both of its washer and bolt pairs.
func run() -> void:
	await clamps_on()
	preload("res://scripts/workshop_save.gd").delete(PATH)
	finish_as("THIGH_CLAMPS_INPUT")

func clamps_on() -> void:
	if not await readied():return
	stages._fill(LEG,stages._slots(LEG,["inner_hoses","rear_pipe_clamp"]))
	var error: String=stages._join_couplings(LEG)
	expect(error.is_empty() and asks("inner_hoses")=="done","supplied through the last hose nut: "+error)
	if not error.is_empty():return
	var kinds := {"upper_pipe_clamp":"lg-520-a","lower_pipe_clamp":"lg-520-b"}
	game.manual_progress.pin(LEG,game.runtime.definition(LEG).manual.find_custom(func(page):return page.get("step_id")=="V08"))
	await frames(3)
	for kind in kinds.values():
		if not await pocketed(kind):return
	expect(game.model.placement_error(LEG,"upper_pipe_clamp","LG-520-A__001").is_empty() and not game.model.placement_error(LEG,"upper_pipe_clamp","LG-520-B__001").is_empty(),"the upper seat rejects the lower block")
	if not await onto("l","upper_pipe_clamp"):return
	for sid in kinds:
		driver.select_kind(kinds[sid]);await frames(3)
		var lit: Array=game.manual_placement_guidance.placements().map(func(goal):return goal.get("sid",""))
		expect(lit==[sid],"%s lights its own seat: %s"%[kinds[sid],lit])
		if not await seated(sid) or not await bolted(sid,[1,2],"w-12","h-12030"):return
	var installed: Dictionary=game.model.assemblies[LEG].slots
	var first: String=installed["upper_pipe_clamp/washer_1"]
	var second: String=installed["lower_pipe_clamp/washer_1"]
	expect(first!=second,"each seat consumes a different W-12")
	await saved([1,1],func(loaded):
		var slots: Dictionary=loaded.model.assemblies[LEG].slots
		return slots["upper_pipe_clamp/washer_1"]==first and slots["lower_pipe_clamp/washer_1"]==second,"both washer identities on their own seats")
	expect(asks("upper_pipe_clamp")=="done" and game.model.integrity_errors().is_empty(),"all three blocks fastened with shared hardware")
