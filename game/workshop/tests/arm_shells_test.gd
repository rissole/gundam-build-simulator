extends "res://tests/arm_lines_test.gd"

func run() -> void:
	await section(0,18,"arm_shells")

func position_for_fit() -> void:
	var j = mast.job
	var slide: bool = j.held and j.supported(j.current()) and j.ops[j.step].verb=="Slide"
	if slide:
		if j.step==8:
			driver.stage_pose("cheek crossing",Vector3(22.11,.04,-4.08))
			await frames(4)
			expect(j.slide_crosses(game.player.global_position),"cheek would brake from this approach")
		await frames(2,false)
		expect(game.manual_cue_marker.pointed.is_equal_approx(j.slide_stand()),"clear aisle before Slide")
	await super.position_for_fit()
	if slide:
		await frames(2,false)
		expect(game.manual_cue_marker.pointed.is_equal_approx(j.entry().point),"seat from working aisle")
