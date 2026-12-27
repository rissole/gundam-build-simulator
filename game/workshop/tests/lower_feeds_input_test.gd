extends "res://tests/knee_feed_input_test.gd"
## V14. Fetch the lower pair, feed it behind the shin and leave the block parked.
func run() -> void:
	await park_feeds()
	preload("res://scripts/workshop_save.gd").delete(PATH)
	finish_as("LOWER_FEEDS_INPUT")

func park_feeds() -> void:
	if not await clamps_done():return
	var error: String=stages._thigh_runs(false,false)
	expect(error.is_empty() and not filled("lower_feeds") and asks("cable_guard")=="done","guard secured before feeding the hoses: "+error)
	game.manual_progress.pin(LEG,game.runtime.definition(LEG).manual.find_custom(func(page):return page.get("step_id")=="V14"))
	await frames(3)
	var lit:=lights()
	expect(lit.shelves==["lg-506-b"] and lit.levers.is_empty(),"with empty hands only the lower pair lights: %s"%lit)
	expect(not game.model.placement_error(LEG,"lower_feeds","LG-506-A__001").is_empty(),"the upper pair cannot go in the lower channel")
	if not await ridden("lower_feeds","lg-506-b","l"):return
	var lines:=couplings()
	expect(asks("crossover_harness")=="done" and not lines.fitted("lower_block") and not lines.request("lower_block").is_empty(),"the crossover stays done, the block waits for its engine")
	await saved([2,1],func(loaded):
		var end=loaded.equipment.get_equipment("line_couplings")
		return loaded.model.assemblies[LEG].slots.lower_feeds=="LG-506-B__001" and not end.made.lower_block,"lower pair parked before the engines")
	if not await down("lower_feeds","l"):return
	expect(asks("lower_feeds")=="done" and game.model.integrity_errors().is_empty(),"both walkways down with the block parked")

func look_again() -> void:
	var up: Vector3=game.player.global_position
	scene=await looked(REAR)
	driver.stage_pose("back on the walkway",up);await frames(4)
